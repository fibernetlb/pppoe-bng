# NetFlow collectors

Open **PPPoE → RADIUS → NetFlow collectors**. Enable **Send to all active RADIUS servers**, review the UDP destination list, then apply. Review the setting again if the active RADIUS configuration changes before Apply.

The BNG mirrors its existing NetFlow v9 stream using the kernel exporter. It takes the collector hosts from the applied PPPoE RADIUS configuration and uses the port and source address already configured on the exporter. The same metering rules and flow cache serve every collector. The collector list reconciles after peer activation and after reboot. Incomplete or inconsistent RADIUS configurations leave the current feed in place.

Before applying, register the BNG's exporter address in each collector. If both collectors maintain accounting for the same sessions, verify quota ownership and which server can send automatic CoA. Confirm actual accepted NetFlow records on each collector after applying.

To return to the original collector, clear **Send to all active RADIUS servers** and review and apply. Use this control before rolling back the dashboard software.

Installing the signed dashboard update adds the control. It briefly restarts the dashboard and configuration agent. Export changes start only after **Review NetFlow → Apply**. PPPoE services keep running.
