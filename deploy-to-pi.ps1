param(
    [string]$User = "dorpi",
    [string]$Host = "192.168.0.216",
    [string]$ImageName = "rpi-camera-stream",
    [string]$Tag = "latest",
    [string]$Platform = "linux/arm64",
    [string]$ContainerName = "rpi-camera-stream",
    [int]$Port = 5000,
    [string]$CaptureMode = "rpicam",
    [string]$CameraSource = "/dev/video0",
    [string]$CameraBackend = "v4l2",
    [int]$CameraWidth = 640,
    [int]$CameraHeight = 480,
    [int]$StreamFps = 10,
    [int]$JpegQuality = 70,
    [double]$RetryDelaySeconds = 0.1
)

$ErrorActionPreference = "Stop"

function Write-Step {
    param([string]$Message)
    Write-Host ""
    Write-Host "==> $Message" -ForegroundColor Cyan
}

$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $scriptDir

$imageRef = "${ImageName}:${Tag}"
$archiveName = "${ImageName}_${Tag}_arm64.tar"
$archivePath = Join-Path $scriptDir $archiveName
$remoteArchive = "/tmp/$archiveName"
$remoteTarget = "$User@$Host"

Write-Step "Checking local prerequisites"
foreach ($cmd in @("docker", "scp", "ssh")) {
    if (-not (Get-Command $cmd -ErrorAction SilentlyContinue)) {
        throw "Missing required command: $cmd"
    }
}

Write-Step "Ensuring buildx builder exists"
try {
    docker buildx inspect pi-builder *> $null
    if ($LASTEXITCODE -ne 0) { throw "builder not found" }
} catch {
    docker buildx create --name pi-builder --use
}
docker buildx use pi-builder
docker buildx inspect --bootstrap | Out-Null

Write-Step "Building ARM64 image: $imageRef"
docker buildx build --platform $Platform -t $imageRef --load .
if ($LASTEXITCODE -ne 0) {
    throw "Build failed."
}

Write-Step "Saving image archive: $archivePath"
if (Test-Path $archivePath) {
    Remove-Item $archivePath -Force
}
docker save -o $archivePath $imageRef
if ($LASTEXITCODE -ne 0) {
    throw "docker save failed."
}

Write-Step "Copying image archive to $remoteTarget"
scp $archivePath "${remoteTarget}:${remoteArchive}"
if ($LASTEXITCODE -ne 0) {
    throw "scp failed."
}

Write-Step "Loading image and restarting container on Raspberry Pi"
$remoteScript = @"
set -euo pipefail
sudo mkdir -p /etc/rpi-camera-stream
sudo touch /etc/rpi-camera-stream/stream.env
docker load -i '$remoteArchive'
docker rm -f '$ContainerName' >/dev/null 2>&1 || true
docker run -d \
  --name '$ContainerName' \
  --restart unless-stopped \
  --privileged \
  -p '$Port:5000' \
  -v /dev:/dev \
  -v /run/udev:/run/udev:ro \
  -v /etc/rpi-camera-stream/stream.env:/app/runtime/stream.env \
  -e HOST=0.0.0.0 \
  -e PORT=5000 \
  -e CAMERA_INDEX=0 \
  -e CAPTURE_MODE='$CaptureMode' \
  -e CAMERA_SOURCE='$CameraSource' \
  -e CAMERA_BACKEND='$CameraBackend' \
  -e CAMERA_WIDTH='$CameraWidth' \
  -e CAMERA_HEIGHT='$CameraHeight' \
  -e STREAM_FPS='$StreamFps' \
  -e JPEG_QUALITY='$JpegQuality' \
  -e RETRY_DELAY_SECONDS='$RetryDelaySeconds' \
  -e LOG_LEVEL=INFO \
  '$imageRef'
rm -f '$remoteArchive'
docker ps --filter "name=$ContainerName" --format "table {{.Names}}\t{{.Image}}\t{{.Status}}\t{{.Ports}}"
"@

ssh $remoteTarget $remoteScript
if ($LASTEXITCODE -ne 0) {
    throw "Remote deploy failed."
}

Write-Step "Deployment completed"
Write-Host "Open stream at: http://$Host`:$Port" -ForegroundColor Green
