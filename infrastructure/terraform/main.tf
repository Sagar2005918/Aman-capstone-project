terraform {
  required_providers {
    kind = { source = "tehcyx/kind", version = "~> 0.5" }
  }
}

resource "kind_cluster" "devops_lab" {
  name            = var.cluster_name
  node_image      = var.node_image
  wait_for_ready  = true
  kind_config {
    kind = "Cluster"
    api_version = "kind.x-k8s.io/v1alpha4"
    node { role = "control-plane" }
    node { role = "worker" }
  }
}
