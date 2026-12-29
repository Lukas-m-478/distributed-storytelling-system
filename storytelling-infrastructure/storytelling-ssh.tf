resource "google_compute_firewall" "storytelling_ssh" {
  allow {
    ports    = ["22"]
    protocol = "tcp"
  }

  description   = "Allow SSH access"
  direction     = "INGRESS"
  name          = "storytelling-ssh"
  network       = google_compute_network.storytelling_vpc.id
  priority      = 1000
  project       = var.project_id
  source_ranges = ["35.235.240.0/20"]
}
