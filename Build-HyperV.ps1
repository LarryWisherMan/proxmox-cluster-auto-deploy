# Configuration
$switchName = "External-lan"
$isoPath = "D:\Work\_Inbox\_IacLab\proxmox-cluster-auto-deploy\iso-output\proxmox-auto-cluster.iso"
$vmPath = "C:\ProgramData\Microsoft\Windows\Virtual Hard Disks\" # Adjust this to your preferred storage location
$diskSize = 50GB

# Node Data
$nodes = @(
  @{ Name = "pve01"; MAC = "aabbccddee01" },
  @{ Name = "pve02"; MAC = "aabbccddee02" },
  @{ Name = "pve03"; MAC = "aabbccddee03" }
)

foreach ($node in $nodes) {
  Write-Host "Creating VM: $($node.Name)" -ForegroundColor Cyan

  # 1. Create the VM (Generation 1)
  $vm = New-VM -Name $node.Name -MemoryStartupBytes 2GB -Generation 1 -SwitchName $switchName -Path $vmPath

  # 2. Create and Attach the VHDX
  $vhdPath = Join-Path $vmPath "$($node.Name)\$($node.Name).vhdx"
  New-VHD -Path $vhdPath -SizeBytes $diskSize -Dynamic
  Add-VMHardDiskDrive -VMName $node.Name -Path $vhdPath -ControllerType IDE -ControllerNumber 0

  # 3. Configure the Network Adapter (Static MAC)
  Set-VMNetworkAdapter -VMName $node.Name -StaticMacAddress $node.MAC

  # 4. Attach the ISO to the DVD Drive
  Set-VMDvdDrive -VMName $node.Name -Path $isoPath -ControllerNumber 1 -ControllerLocation 0

  Write-Host "Successfully configured $($node.Name)" -ForegroundColor Green
}
