terraform {
  required_providers {
    docker = {
      source  = "kreuzwerker/docker"
      version = ">= 3.0"
    }
  }
}

# ---------------------------------------------------------
# docker-net-dhcp
# ---------------------------------------------------------

locals {
  dhcp_plugin_image = "ghcr.io/claymore666/docker-net-dhcp:latest"
}

resource "null_resource" "dhcp_plugin" {
  triggers = {
    plugin_image = local.dhcp_plugin_image
    state_dir    = "/var/lib/net-dhcp"
  }

  provisioner "local-exec" {
    command = <<-EOT
      mkdir -p ${self.triggers.state_dir} && \
      (docker plugin inspect ${self.triggers.plugin_image} >/dev/null 2>&1 || \
       docker plugin install ${self.triggers.plugin_image} --grant-all-permissions)
    EOT
  }

  provisioner "local-exec" {
    when    = destroy
    command = "docker plugin disable -f ${self.triggers.plugin_image} >/dev/null 2>&1; docker plugin rm -f ${self.triggers.plugin_image} >/dev/null 2>&1 || true"
  }
}

resource "null_resource" "dhcp_network_cleanup" {
  depends_on = [null_resource.dhcp_plugin]

  triggers = {
    network_name = var.macvlan_name
  }

  provisioner "local-exec" {
    when    = destroy
    command = "docker network rm -f ${self.triggers.network_name} >/dev/null 2>&1 || true"
  }
}

# ---------------------------------------------------------
# Macvlan network (created if missing)
# ---------------------------------------------------------

resource "docker_network" "macvlan" {
  name        = var.macvlan_name
  driver      = local.dhcp_plugin_image
  ipam_driver = local.dhcp_plugin_image
  depends_on  = [null_resource.dhcp_network_cleanup]

  options = {
    mode   = "macvlan"
    parent = var.macvlan_parent_iface
  }
}

# ---------------------------------------------------------
# Shim interface
# ---------------------------------------------------------

resource "null_resource" "shim_add_local_interface" {
  depends_on = [docker_network.macvlan]

  triggers = {
    shim_name    = var.macvlan_shim_name
    parent_iface = var.macvlan_parent_iface
  }

  provisioner "local-exec" {
    command = "ip link show ${var.macvlan_shim_name} >/dev/null 2>&1 || ip link add ${var.macvlan_shim_name} link ${var.macvlan_parent_iface} type macvlan mode bridge"
  }

  provisioner "local-exec" {
    when    = destroy
    command = "ip link show ${self.triggers.shim_name} >/dev/null 2>&1 && ip link del ${self.triggers.shim_name} || true"
  }
}

resource "null_resource" "shim_ip_range_delegation" {
  depends_on = [null_resource.shim_add_local_interface]

  triggers = {
    shim_name = var.macvlan_shim_name
    shim_ip   = var.macvlan_shim_ip
  }

  provisioner "local-exec" {
    command = "ip addr show dev ${var.macvlan_shim_name} | grep -q '${var.macvlan_shim_ip}/32' || ip addr add ${var.macvlan_shim_ip}/32 dev ${var.macvlan_shim_name}"
  }
}

resource "null_resource" "shim_if_up" {
  depends_on = [null_resource.shim_ip_range_delegation]

  triggers = {
    shim_name = var.macvlan_shim_name
    ip_range  = var.macvlan_ip_range
  }

  provisioner "local-exec" {
    command = "ip link set ${var.macvlan_shim_name} up && ip route replace ${var.macvlan_ip_range} dev ${var.macvlan_shim_name}"
  }

  provisioner "local-exec" {
    when    = destroy
    command = "ip route del ${self.triggers.ip_range} dev ${self.triggers.shim_name} >/dev/null 2>&1 || true"
  }
}
