from lib.core import json_open, cli

class generate:
    def __call__(self) -> None:
        try:
            commands = []

            cli()
            data = json_open(path="config/dhcp_config.json")["dhcp_config"]

            if not self.verify(data):
                return

            output = data.get("output")
            action = data.get("action")
            bridge = data.get("bridge_name")
            pool = data.get("pool_name")
            gateway = data.get("gateway")
            addr = data.get("address")
            dnss = data.get("dns_server")
            range_start = data.get("ranges").get("start")
            range_end = data.get("ranges").get("end")
            dhcp = data.get("dhcp_name")
            dns_allow = data.get("dns_allow")
            dns_firewall_allow = data.get("dns_wan_security")
            dns_wan = data.get("wan_port")

            commands.append(f"/ip pool {action} name={pool} ranges={range_start}-{range_end}\n")
            print(f"Generate-info: created command for {action} pool with name={pool} and ranges={range_start}-{range_end}.")

            dnslist = ",".join(dnss)

            commands.append(f"/ip dhcp-server network {action} address={addr} gateway={gateway} dns-server={dnslist}\n")
            print(f"Generate-info: created command for {action} dhcp network with address={addr}, gateway={gateway} and dns-server={dnslist}.")

            commands.append(f"/ip dhcp-server {action} name={dhcp} interface={bridge} address-pool={pool} disabled=no\n")
            print(f"Generate-info: created command for {action} dhcp with name={dhcp}, interface={bridge} and address-pool={pool}.")

            if dns_allow:
                commands.append(f"/ip dns set servers={dnslist} allow-remote-requests=yes\n")
                print(f"Generate-info: created command for set dns servers={dnslist}.")

            if dns_firewall_allow:
                commands.append(f"/ip firewall filter {action} chain=input in-interface={dns_wan} protocol=udp dst-port=53 action=drop comment=\"Drop WAN DNS UDP\"\n")
                commands.append(f"/ip firewall filter {action} chain=input in-interface={dns_wan} protocol=tcp dst-port=53 action=drop comment=\"Drop WAN DNS TCP\"\n")
                print(f"Generate-info: created firewall command for WAN DNS.")

            with open(f"output/{output}", "w", encoding="utf-8") as f:
                f.writelines(commands)

        except Exception as e:
            raise Exception(e)

    def verify(self, data: dict) -> bool:
        output = data.get("output")
        action = data.get("action")
        bridge = data.get("bridge_name")
        pool = data.get("pool_name")
        gateway = data.get("gateway")
        addr = data.get("address")
        dnss = data.get("dns_server")
        range_start = data.get("ranges").get("start")
        range_end = data.get("ranges").get("end")
        dhcp = data.get("dhcp_name")
        dns_allow = data.get("dns_allow")
        dns_firewall_allow = data.get("dns_wan_security")
        dns_wan = data.get("wan_port")

        flag = True

        print("Json-info: output-data is correct.") if output else (print("Json-error: output-data is incorrect."), flag := False)
        print("Json-info: action-data is correct.") if action and (action == "add" or action == "set") else (print("Json-error: action-data is incorrect."), flag := False)
        print("Json-info: bridge-data is correct.") if bridge else (print("Json-error: bridge-data is incorrect."), flag := False)
        print("Json-info: pool-data is correct.") if pool else (print("Json-error: pool-data is incorrect."), flag := False)
        print("Json-info: addr-data is correct.") if addr else (print("Json-error: addr-data is incorrect."), flag := False)
        print("Json-info: dns-data is correct.") if dnss else (print("Json-error: dns-data is incorrect."), flag := False)
        print("Json-info: range-start-data is correct.") if range_start else (print("Json-error: range-start-data is incorrect."), flag := False)
        print("Json-info: range-end-data is correct.") if range_end else (print("Json-error: range-end-data is incorrect."), flag := False)
        print("Json-info: dhcp-data is correct.") if dhcp else (print("Json-error: dhcp-data is incorrect."), flag := False)
        print("Json-info: dns-allow-data is correct.") if dns_allow == True or dns_allow == False else (print("Json-error: dns-allow-data is incorrect."), flag := False)
        print("Json-info: dns-firewall-data is correct.") if (dns_firewall_allow == True and dns_wan) or dns_firewall_allow == False else (print("Json-error: dns-firewall-data is incorrect."), flag := False)

        return flag

if __name__ == "__main__":
    generate()()