# docs/terraform

MacVlan setup is currently handled by terraform.

## Quickstart

```bash
# On Debian based
curl --proto '=https' --tlsv1.2 -fsSL https://get.opentofu.org/install-opentofu.sh -o /tmp/install-opentofu.sh
chmod +x /tmp/install-opentofu.sh
/tmp/install-opentofu.sh --install-method deb
```

```shell
# Just macvlan
sudo -E tofu apply -target="module.macvlan"
```

```shell
# Apply everything
sudo -E tofu apply
```
