terraform {
  backend "local" {
    path = "/state/terraform.tfstate"
  }

  required_providers {
    docker = {
      source = "kreuzwerker/docker"
    }
  }
}

provider "docker" {
  host = "unix:///var/run/docker.sock"
}
