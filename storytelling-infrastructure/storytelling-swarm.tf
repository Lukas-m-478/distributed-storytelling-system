resource "google_compute_firewall" "storytelling_swarm" {
  allow {
    ports    = ["2377", "7946"]
    protocol = "tcp"
  }

  allow {
    ports    = ["7946", "4789"]
    protocol = "udp"
  }

  description   = "Allow Docker swarm communication"
  direction     = "INGRESS"
  name          = "storytelling-swarm"
  network       = google_compute_network.storytelling_vpc.id
  priority      = 1000
  project       = var.project_id
  source_ranges = ["10.0.0.0/24"]
}