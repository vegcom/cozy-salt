output "opentofu_ip" {
  description = "Leased macvlan IP address of the OpenTofu runner container"
  value       = try(docker_container.opentofu.network_data[0].ip_address, "")
}
