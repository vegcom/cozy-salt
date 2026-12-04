output "macvlan_network_id" {
  description = "Docker network ID of the macvlan"
  value       = docker_network.macvlan.id
}

output "macvlan_name" {
  description = "Name of the Macvlan network"
  value       = docker_network.macvlan.name
}

output "macvlan_parent_iface" {
  description = "Parent interface the macvlan rides on"
  value       = var.macvlan_parent_iface
}

output "macvlan_subnet" {
  description = "Subnet for the macvlan network"
  value = (
    try(one(docker_network.macvlan.ipam_config).subnet, "") != "" &&
    try(one(docker_network.macvlan.ipam_config).subnet, "") != "0.0.0.0/0"
    ? one(docker_network.macvlan.ipam_config).subnet
    : var.macvlan_subnet
  )
}

output "macvlan_gateway" {
  description = "Gateway for the macvlan network"
  value = (
    try(one(docker_network.macvlan.ipam_config).gateway, "") != ""
    ? one(docker_network.macvlan.ipam_config).gateway
    : var.macvlan_gateway
  )
}

output "macvlan_ip_range" {
  description = "DHCP / shim routed IP range for containers"
  value       = var.macvlan_ip_range
}

output "macvlan_shim_name" {
  description = "Host-side shim interface name"
  value       = var.macvlan_shim_name
}

output "macvlan_shim_ip" {
  description = "Host-side shim interface IP"
  value       = var.macvlan_shim_ip
}
