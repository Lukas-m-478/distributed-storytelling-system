resource "google_compute_network" "storytelling_vpc" {
  auto_create_subnetworks                   = false
  description                               = "Private network for CO3219 coursework"
  name                                      = "storytelling-vpc"
  network_firewall_policy_enforcement_order = "AFTER_CLASSIC_FIREWALL"
  project                                   = var.project_id
  routing_mode                              = "REGIONAL"
}
