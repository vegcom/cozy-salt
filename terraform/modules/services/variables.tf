variable "network_name" {
  description = "Docker network name to attach services to"
  type        = string
}

variable "terraform_dir" {
  description = "Absolute host path to the root terraform directory"
  type        = string
}

variable "tz" {
  description = "Timezone for containers"
  type        = string
  default     = "America/New_York"
}
