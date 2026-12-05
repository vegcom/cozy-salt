# cozy-salt

```plain
   ╭────────────────────────────────────────╮
   │    cozy‑salt — a comfy little salt     │
   ╰────────────────────────────────────────╯
                   (^-^)
                          ✧
                         ✧ ✧     Q(-_-q)
                       ✧  ✧  ✧
                         ✧ ✧
                          ✧
           (づ｡◕‿‿◕｡)づ
```

> [!IMPORTANT] SaltStack IaC for cozy places. </br> - Master and Syndic runs in containers.

> [!INFO]- [AI-generated docs available on DeepWiki](https://deepwiki.com/vegcom/cozy-salt)
> [![Ask DeepWiki](https://deepwiki.com/badge.svg)](https://deepwiki.com/vegcom/cozy-salt)
> auto-generated, may drift. docs derived from `main` branch.
>
> - `main` may be beehind `develop` on features

## Quick Start

[enroll new devices](#enrollment)

> [!NOTE]- clone & cd
>
> ```bash
> # <3
> git pull --recursive git@github.com:vegcom/cozy-salt.git
> cd cozy-salt
> ```

> [!NOTE]+ coming over for tea
>
> ```bash
> # We keep git hooks here for easy sharing <3
> git config --local core.hooksPath
>
> # Have an existing conda? use our direnv .envrc
> direnv allow
> ```

> [!WARNING]+ DirEnv
>
> `direnv` can run commands with the same access you have.
>
> - [direnv.net/docs](https://direnv.net/docs)
> - [github.com/direnv/direnv](https://github.com/direnv/direnv)

## Structure

> [!TIP]+ Paths
>
> ```plain
> srv/salt/          # Salt states (linux/, windows/, common/)
> srv/pillar/        # Pillar data (config per minion)
> provisioning/      # Files to deploy (configs, scripts, templates)
> scripts/           # Enrollment, Docker entrypoints, utilities
> ```

## Networking

> [!INFO]+ MacVlan setup
>
> > [!CAUTION]- expected docker plugin driver changes incoming.
> > You may review the following to determine if this fits your deployment setup:
> >
> > - `docs/terraform.md`
> > - `docs/docker.md`
> > - `docs/docker.md`
>
> > [!WARNING]+ A note on standins
> >
> > > [!INFO]+ `10.0.0.0/16` is a standin
> > >
> > > - make sure every host that needs on is includd in your subnet
> >
> > > [!INFO]+ `10.0.0.1` is a standin
> > >
> > > - this is to reflect the NAT gateway
> >
> > > [!INFO]+ `10.0.0.254` is a standin
> > >
> > > - this is a unused `ping 10.0.0.254` host in your available netspace
>
> > [!IMPORTANT]+ Create macvlan
> >
> > ```bash
> > docker network create -d macvlan \
> >   --subnet=10.0.0.0/16 \
> >   --gateway=10.0.0.1 \
> >   -o parent=eth0 \
> >   frontend
> > ```
>
> > [!WARNING]- IP allocation
> >
> > - `10.0.0.254` is an unassigned IP
>
> > [!IMPORTANT]+ MacVlan shim
> >
> > ```bash
> > # to remove
> > ip link delete frontend-shim
> > ```
> >
> > ```bash
> > # to create
> > ip link add frontend-shim link eth0 type macvlan mode bridge
> > ip addr add 10.0.0.254/16 dev frontend-shim
> > ip link set frontend-shim up
> > ```
>
> > [!WARNING]- IP allocation
> > `10.0.0.220` is the default salt master IP
>
> > [!IMPORTANT]+ Adding routes
> >
> > ```bash
> > ip route add 10.0.0.220/32 dev frontend-shim
> > ```

## Pillar Configuration

> [!INFO] Pillar Roots: `srv/pillar`
>
> > [!IMPORTANT]+ **Hierarchy** (later levels override earlier)
> >
> > 1. **Global defaults**: `srv/pillar/linux/init.sls`, `srv/pillar/windows/init.sls`, `srv/pillar/dist/*.sls`
> > 1. **Hardware classes**: `srv/pillar/hardware/` (e.g., `galileo.sls` for Steam Deck)
> > 1. **Per-host overrides**: `srv/pillar/host/example.sls` (copy template, rename to hostname)
> > 1. **User configurations**: `srv/pillar/users/` (individual user configs, see `demo.sls` template)
> > 1. **Secrets**: `srv/pillar/secrets/init.sls` (gitignored, tokens/credentials)
>
> > [!WARNING]+ **User Management**:
> >
> > - **Global**: `srv/pillar/common/users.sls` - managed users list + shared GitHub tokens
> >
> > ---
> >
> > - **Per-user**: `srv/pillar/users/{username}.sls` - individual user configs
> >   - Template: `srv/pillar/users/demo.sls`
> >   - Copy template and rename to username (e.g., `newuser.sls`)
> >   - Includes: groups, SSH keys, git config (email/name), personal tokens
> >   - Tokens merge with global tokens automatically
>
> > [!WARNING]+ **Git Credentials**:
> >
> > - Stored in `.git-credentials` with format: `https://username:token@github.com`
> > - Deployed per-user via `srv/salt/common/gitconfig.sls`
> > - `.gitconfig.local` auto-populated with `[user]` section if email/name in pillar
> > - See `srv/pillar/users/demo.sls` for structure

## Enrollment

> [!IMPORTANT]- Install salt using your Package Manager
> <https://docs.saltproject.io/salt/install-guide/en/latest/topics/downloads.html>
>
> > [!INFO]+ Windows
> >
> > ```pwsh
> > winget install --scope machine SaltStack.SaltMinion
> > ```
>
> > [!INFO]+ Debian derived
> >
> > - <https://packages.broadcom.com/artifactory/saltproject-deb>
> > - <https://docs.saltproject.io/salt/install-guide/en/latest/topics/install-by-operating-system/linux-deb.html>
>
> > [!INFO]+ Redhat derived
> >
> > - <https://packages.broadcom.com/artifactory/saltproject-rpm>
> > - <https://docs.saltproject.io/salt/install-guide/en/latest/topics/install-by-operating-system/linux-rpm.html>

> [!IMPORTANT]+ Notes and stuff
>
> > [!INFO]- [Twilite-Theme](https://github.com/vegcom/Twilite-Theme)
> > leverages **Twilite** _"A theme for those who love a cute purple hue."_ a bit much,
> > you'll get over it.
>
> > [!INFO]+ Little wins
> >
> > - [Arch onedir fix](https://github.com/saltstack/salt-bootstrap/pull/2101)

---

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) for the **3 rules** and development workflow.

## Authors

- Listed in [AUTHORS.md](AUTHORS.md)

## Thanks ♡

- <https://github.com/saltstack/salt>
- <https://github.com/erwindon/SaltGUI>

[docs/docker.md](./docs/docker.md)
