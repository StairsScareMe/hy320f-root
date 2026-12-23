#!/system/bin/sh
{
  # wait for full boot, then act fast
  c=0
  while [ "$(getprop sys.boot_completed)" != "1" ] && [ $c -lt 120 ]; do sleep 1; c=$((c+1)); done
  # enable Magisk root over ADB for future tweaks
  magisk --sqlite "REPLACE INTO settings (key,value) VALUES('root_access',3)"
  magisk --sqlite "REPLACE INTO policies (uid,policy,until,logging,notification) VALUES(2000,2,0,1,0)"
  # make Dareal OS the home (MagcubicOS stays enabled + reachable from the Dareal drawer for keystone/projector settings)
  cmd package set-home-activity com.dareal.os/.Home
  am start -n com.dareal.os/.Home
} &
