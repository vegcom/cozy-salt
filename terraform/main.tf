module "macvlan" {
  source = "./modules/macvlan"

  macvlan_name         = var.macvlan_name
  macvlan_parent_iface = var.macvlan_parent_iface
  macvlan_subnet       = var.macvlan_subnet
  macvlan_gateway      = var.macvlan_gateway
  macvlan_ip_range     = var.macvlan_ip_range
  macvlan_shim_name    = var.macvlan_shim_name
  macvlan_shim_ip      = var.macvlan_shim_ip
}

module "services" {
  source = "./modules/services"

  network_name  = module.macvlan.macvlan_name
  terraform_dir = abspath(path.root)
}