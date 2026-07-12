## Deployment
- Open a session with a device running Ubuntu (required primarily for the installation script), where the ground station server will be hosted from
- Clone the repo to this device, to your home directory (needed for the install script)
- `cd` into `payload_groundstation/deploy`
- Run `./install.sh`
- Ensure tailscale is running (`sudo tailscale up`), and login to the tailnet you want the device to be connected to (this will allow you to access the groundstation from anywhere, as long as you are on the same tailnet and the device serving the groundstation frontend has internet access)

## Access (with Tailscale)
If the device running the groundstation frontend has been added to a tailnet, join this tailnet from any device. Then, you can navigate to http://{hostname}/payload/ to access the groundstation.
