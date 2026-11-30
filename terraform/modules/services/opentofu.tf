terraform {
  required_providers {
    docker = {
      source = "kreuzwerker/docker"
    }
  }
}

resource "docker_volume" "opentofu_state" {
  name = "cozy_opentofu_state"

  lifecycle {
    prevent_destroy = true
  }
}

resource "docker_image" "opentofu" {
  name         = "ghcr.io/opentofu/opentofu:latest"
  keep_locally = true
}

resource "docker_container" "opentofu" {
  name         = "cozy_salt_opentofu"
  hostname     = "opentofu"
  image        = docker_image.opentofu.image_id
  restart      = "unless-stopped"
  user         = "0:0"
  network_mode = "bridge"

  entrypoint  = ["/bin/sh", "-c"]
  command     = ["trap : TERM INT; sleep infinity & wait"]
  working_dir = "/workspace/terraform"

  env = [
    "TF_DATA_DIR=/state/.terraform",
    "TZ=${var.tz}",
  ]

  volumes {
    volume_name    = docker_volume.opentofu_state.name
    container_path = "/state"
  }

  volumes {
    host_path      = abspath(var.terraform_dir)
    container_path = "/workspace/terraform"
  }

  volumes {
    host_path      = "/var/run/docker.sock"
    container_path = "/var/run/docker.sock"
  }

  labels {
    label = "cozy.service"
    value = "opentofu"
  }
  labels {
    label = "cozy.project"
    value = "cozy-salt"
  }
  labels {
    label = "cozy.namespace"
    value = "lifecycle"
  }
}
