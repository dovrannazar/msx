# Family Workout

A home workout app for the TV, opened with Media Station X. Profiles are saved on the TV, not here.

## Run it from a Debian server

```
git clone https://github.com/dovrannazar/msx.git
sudo sh msx/server/install.sh
```

This needs Python 3 and systemd. It adds one small read-only service, `family-workout`, on port 8099, and prints the address to type into Media Station X (Settings, Start Parameter, Setup, with the security lock off).

- Another port: `sudo sh msx/server/install.sh 8123`
- Update: `git -C msx pull`, then run the installer again
- Remove: `sudo sh msx/server/install.sh remove`
