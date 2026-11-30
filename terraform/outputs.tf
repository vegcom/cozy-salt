# ---------------------------------------------------------
#
# ---------------------------------------------------------

output "macvlan_network_id" {
  description = "Docker network ID of the macvlan"
  value       = module.macvlan.macvlan_network_id
}

output "macvlan_name" {
  description = "Name of the Macvlan network"
  value       = module.macvlan.macvlan_name
}

output "macvlan_parent_iface" {
  description = "Parent interface the macvlan rides on"
  value       = module.macvlan.macvlan_parent_iface
}

output "macvlan_subnet" {
  description = "Subnet for the macvlan network"
  value       = module.macvlan.macvlan_subnet
}

output "macvlan_gateway" {
  description = "Gateway for the macvlan network"
  value       = module.macvlan.macvlan_gateway
}

output "macvlan_ip_range" {
  description = "DHCP / shim routed IP range for containers"
  value       = module.macvlan.macvlan_ip_range
}

output "macvlan_shim_name" {
  description = "Host-side shim interface name"
  value       = module.macvlan.macvlan_shim_name
}

output "macvlan_shim_ip" {
  description = "Host-side shim interface IP"
  value       = module.macvlan.macvlan_shim_ip
}

# ---------------------------------------------------------
#
# ---------------------------------------------------------

output "opentofu_ip" {
  description = "Leased macvlan IP address of the OpenTofu runner container"
  value       = module.services.opentofu_ip
}
