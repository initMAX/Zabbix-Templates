#!/bin/bash

touch /var/log/selinux_denials.log
chmod 644 /var/log/selinux_denials.log

tail -n 0 -F /var/log/audit/audit.log | grep --line-buffered -E "avc:\s+denied" >> /var/log/selinux_denials.log

