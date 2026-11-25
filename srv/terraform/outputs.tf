output "macvlan_network_id" {
  description = "Docker network ID of the macvlan"
  value       = data.docker_network.macvlan.id
}


output "macvlan_name" {
  description = "Name of the Macvlan network"
  value       = var.macvlan_name
}

output "macvlan_parent_iface" {
  description = "Parent interface the macvlan rides on"
  value       = var.macvlan_parent_iface
}

output "macvlan_subnet" {
  description = "Subnet for the macvlan network"
  value       = var.macvlan_subnet
}

output "macvlan_gateway" {
  description = "Gateway for the macvlan network"
  value       = var.macvlan_gateway
}

output "macvlan_shim_name" {
  description = "Host-side shim interface name"
  value       = var.macvlan_shim_name
}

output "macvlan_shim_ip" {
  description = "Host-side shim interface IP"
  value       = var.macvlan_shim_ip
}
