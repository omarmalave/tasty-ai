## Why
Hosted chat needs model access while keeping provider credentials on the server and limiting spending across deployments.
## What Changes
Enable explicit provider actions only with a server credential and check provider usage before spending.
## Impact
Render and local paid calls share a key. Keep the anonymous surface limited to health.
