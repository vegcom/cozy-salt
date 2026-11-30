variable "macvlan_name" {
  description = "Name of the Macvlan network"
  type        = string
  default     = "front"
}

variable "macvlan_parent_iface" {
  description = "Parent interface for Macvlan"
  type        = string
}

variable "macvlan_subnet" {
  description = "Subnet for Macvlan network"
  type        = string
}

variable "macvlan_gateway" {
  description = "Gateway for Macvlan network"
  type        = string
}

variable "macvlan_ip_range" {
  description = "IP range for Macvlan network allocation"
  type        = string
}

variable "macvlan_shim_name" {
  description = "Name for Macvlan network shim interface"
  type        = string
}

variable "macvlan_shim_ip" {
  description = "Address for Macvlan network shim interface"
  type        = string
}
