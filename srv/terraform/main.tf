terraform {
  required_providers {
    docker = {
      source = "kreuzwerker/docker",
    }
  }
}

provider "docker" { host = "unix:///var/run/docker.sock" }

# ---------------------------------------------------------
# Macvlan network (pre-existing, read-only)
# ---------------------------------------------------------

data "docker_network" "macvlan" {
  name = var.macvlan_name
}

# ---------------------------------------------------------
# Shim interface
# ---------------------------------------------------------

resource "null_resource" "shim_add_local_interface" {
  depends_on = [data.docker_network.macvlan]

  triggers = {
    shim_name    = var.macvlan_shim_name
    parent_iface = var.macvlan_parent_iface
  }

  provisioner "local-exec" {
    command = "ip link show ${var.macvlan_shim_name} >/dev/null 2>&1 || sudo -n ip link add ${var.macvlan_shim_name} link ${var.macvlan_parent_iface} type macvlan mode bridge"
  }

  provisioner "local-exec" {
    when    = destroy
    command = "ip link show ${self.triggers.shim_name} >/dev/null 2>&1 && sudo -n ip link del ${self.triggers.shim_name} || true"
  }
}

resource "null_resource" "shim_ip_range_delegation" {
  depends_on = [null_resource.shim_add_local_interface]

  triggers = {
    shim_name = var.macvlan_shim_name
    shim_ip   = var.macvlan_shim_ip
  }

  provisioner "local-exec" {
    command = "ip addr show dev ${var.macvlan_shim_name} | grep -q ${var.macvlan_shim_ip} || sudo -n ip addr add ${var.macvlan_shim_ip}/24 dev ${var.macvlan_shim_name}"
  }
}

resource "null_resource" "shim_if_up" {
  depends_on = [null_resource.shim_ip_range_delegation]

  triggers = {
    shim_name = var.macvlan_shim_name
  }

  provisioner "local-exec" {
    command = "sudo -n ip link set ${var.macvlan_shim_name} up"
  }
}
