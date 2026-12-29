resource "google_compute_subnetwork" "storytelling_subnet" {
  description                = "Subnet for storytelling VMs"
  ip_cidr_range              = "10.0.0.0/24"
  name                       = "storytelling-subnet"
  network                    = google_compute_network.storytelling_vpc.id
  private_ipv6_google_access = "DISABLE_GOOGLE_ACCESS"
  project                    = var.project_id
  purpose                    = "PRIVATE"
  region                     = "europe-west2"
  stack_type                 = "IPV4_ONLY"
}
