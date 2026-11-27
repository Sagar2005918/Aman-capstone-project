variable "cluster_name" {
  description = "Local Kind cluster name"
  type = string
  default = "eventhub-lab"
}
variable "node_image" {
  description = "Pinned Kind node image for reproducibility"
  type = string
  default = "kindest/node:v1.31.4"
}
