#!/usr/bin/env bash
set -Eeuo pipefail
umask 077

hold_seconds=${1:?supply an observation window in seconds}
[[ $hold_seconds =~ ^[1-9][0-9]{0,2}$ ]]
array=/dev/md/abrnoc-lab
lab_dir=$(mktemp -d /var/tmp/abrnoc-raid.XXXXXXXX)
loop_a=
loop_b=
array_uuid=
create_attempted=false

verify_loop() {
    local loop=$1 file=$2
    [[ $loop =~ ^/dev/loop[0-9]+$ ]]
    [[ -b $loop && -f $file ]]
    [[ $(losetup --list --noheadings --output BACK-FILE "$loop") == "$file" ]]
}

read_uuid() {
    mdadm --detail --export "$array" | sed -n 's/^MD_UUID=//p'
}

cleanup() {
    local status=$? cleanup_failed=0
    trap - EXIT INT TERM
    set +e
    if [[ -n $array_uuid ]]; then
        if [[ $(read_uuid) == "$array_uuid" ]] &&
            verify_loop "$loop_a" "$lab_dir/member-a" &&
            verify_loop "$loop_b" "$lab_dir/member-b"; then
            mdadm --stop "$array" || cleanup_failed=1
        else
            cleanup_failed=1
        fi
    elif $create_attempted; then
        # A failed or interrupted create may need inspection before touching either loop.
        cleanup_failed=1
    fi
    if (( ! cleanup_failed )); then
        if [[ -n $loop_b ]]; then
            verify_loop "$loop_b" "$lab_dir/member-b" && losetup --detach "$loop_b" || cleanup_failed=1
        fi
        if [[ -n $loop_a ]]; then
            verify_loop "$loop_a" "$lab_dir/member-a" && losetup --detach "$loop_a" || cleanup_failed=1
        fi
    fi
    if (( ! cleanup_failed )) && [[ -n $loop_a || -n $loop_b ]]; then
        udevadm settle --timeout=15 || cleanup_failed=1
        [[ -z $(losetup --associated "$lab_dir/member-a") ]] || cleanup_failed=1
        [[ -z $(losetup --associated "$lab_dir/member-b") ]] || cleanup_failed=1
    fi
    if (( cleanup_failed )); then
        printf 'Cleanup requires console inspection: %s (loops %s %s, array UUID %s)\n' \
            "$lab_dir" "$loop_a" "$loop_b" "$array_uuid" >&2
        exit 1
    fi
    rm -f -- "$lab_dir/member-a" "$lab_dir/member-b"
    rmdir -- "$lab_dir" || exit 1
    printf 'Lab loop devices and backing files removed at %s\n' "$(date -u +%FT%TZ)"
    exit "$status"
}
trap cleanup EXIT
trap 'exit 130' INT
trap 'exit 143' TERM

# The array name is reserved for this test. Never reuse a pre-existing array.
exec 9>/run/lock/abrnoc-raid.lock
flock -n 9
[[ ! -e $array && ! -L $array ]]
truncate -s 128M "$lab_dir/member-a" "$lab_dir/member-b"
loop_a=$(losetup --find --show --nooverlap "$lab_dir/member-a")
loop_b=$(losetup --find --show --nooverlap "$lab_dir/member-b")
verify_loop "$loop_a" "$lab_dir/member-a"
verify_loop "$loop_b" "$lab_dir/member-b"
[[ $loop_a != "$loop_b" ]]

create_attempted=true
timeout 25 mdadm --create "$array" --name abrnoc-lab --metadata=1.2 --level=1 \
    --raid-devices=2 --bitmap=none "$loop_a" "$loop_b" </dev/null
udevadm settle --timeout=15
array_uuid=$(read_uuid)
[[ -n $array_uuid ]]
md_device=$(basename "$(readlink -f "$array")")
[[ $md_device =~ ^md[0-9]+$ ]]
timeout 90 bash -c '
    while [[ $(<"$1/md/sync_action") != idle ]]; do sleep 1; done
' _ "/sys/block/$md_device"
[[ $(<"/sys/block/$md_device/md/degraded") == 0 ]]
printf 'Healthy lab array %s (%s) at %s\n' "$md_device" "$array_uuid" "$(date -u +%FT%TZ)"
awk -v dev="$md_device" '$1 == dev { print; getline; print }' /proc/mdstat

verify_loop "$loop_a" "$lab_dir/member-a"
[[ $(read_uuid) == "$array_uuid" ]]
mdadm --manage "$array" --fail "$loop_a"
[[ $(<"/sys/block/$md_device/md/degraded") == 1 ]]
printf 'Degraded lab array %s at %s, holding for %ss\n' "$md_device" "$(date -u +%FT%TZ)" "$hold_seconds"
awk -v dev="$md_device" '$1 == dev { print; getline; print }' /proc/mdstat
sleep "$hold_seconds"
