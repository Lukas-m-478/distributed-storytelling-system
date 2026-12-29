resource "google_compute_instance" "storytelling_vm3" {
  boot_disk {
    auto_delete = true
    device_name = "storytelling-vm3"

    initialize_params {
      image = "https://www.googleapis.com/compute/beta/projects/ubuntu-os-cloud/global/images/ubuntu-2204-jammy-v20261124"
      size  = 20
      type  = "pd-standard"
    }

    mode = "READ_WRITE"
  }

  confidential_instance_config {
    enable_confidential_compute = false
  }

  deletion_protection = true
  description         = "Docker Swarm manager node 2"

  labels = {
    managed-by-cnrm = "true"
  }

  machine_type = "e2-medium"

  name = "storytelling-vm3"

  network_interface {
    access_config {
      network_tier = "STANDARD"
    }

    network            = google_compute_network.storytelling_vpc.id
    network_ip         = "10.0.0.4"
    stack_type         = "IPV4_ONLY"
    subnetwork         = google_compute_subnetwork.storytelling_subnet.id
    subnetwork_project = var.project_id
  }

  project = var.project_id

  reservation_affinity {
    type = "ANY_RESERVATION"
  }

  scheduling {
    automatic_restart   = true
    on_host_maintenance = "MIGRATE"
    provisioning_model  = "STANDARD"
  }

  shielded_instance_config {
    enable_integrity_monitoring = true
    enable_secure_boot          = true
    enable_vtpm                 = true
  }

  zone = "europe-west2-c"
}