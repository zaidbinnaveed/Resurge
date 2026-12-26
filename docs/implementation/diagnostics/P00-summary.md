# P00 environment manifest

LOW_MEMORY v1 uses configs/LOW_MEMORY.env. Usable RAM is approximately 7.87 GiB. Free memory varies. Keep tests sequential and reserve host headroom. Reprofile and rerun cumulative gates per blueprint section 12 before raising limits on another machine. Future dependencies remain PENDING.

2026-12-26. Windows 10 Pro, PowerShell 5.1.19041.3803 Restricted, Git 2.56.1.windows.2, Git Bash 5.3.20. i7-8550U, Radeon 520 and UHD 620, 8250524 KiB visible memory, 80486510592 bytes free on C at preflight. Below section 12 planning capacity.

WSL executable detected, distro unverified. Python Store alias failed. No usable pip, uv, Docker, Podman, kind, kubectl, Helm, gh or Gitleaks on checked PATH. Compose plugin unavailable without Docker. No tool installation. See ADR 1 for proposed versions and installation path.

Sandbox denied CIM, Git fetch metadata and Bash signal pipe. Host inventory, fetch and Bash version succeeded with reviewed permissions. Git credential manager lists the owner account. GitHub reports public main default and push permission. Actual push, workflow permission and branch protection unverified. Git author unset.
