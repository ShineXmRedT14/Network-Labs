from lib.core import cli, json_open

class generate:
    def __call__(self) -> None:
        try:
            commands = []

            cli()
            data = json_open(path="config/vrrp_config.json")["vrrp_config"]

            if not self.verify(data):
                return

            output = data.get("output")
            action = data.get("action")
            vrrp = data.get("vrrp_name")
            priority = data.get("priority")
            interfaces = data.get("interfaces")
            vrrp_ids = data.get("vrrp_ids")
            gateways = data.get("gateways")

            newdat = self.parser(interfaces=interfaces, gateways=gateways)

            for ids in vrrp_ids:
                uses = []

                for iface in interfaces:
                    if newdat[iface]["vrrp"] == ids:
                        uses.append(newdat[iface]["ifa"])

                if uses:
                    for ifa in uses:
                        commands.append(f"/interface vrrp {action} interface={ifa} name={vrrp}{ids} vrid={ids} priority={priority}\n")
                        print(f"Generate-info: created command for {action} vrrp with interface={ifa} name={vrrp}{ids} vrid={ids} priority={priority}.")
                else:print(f"Generate-error: can not find interface with this vrrp id: {ids}.")

            for ids in vrrp_ids:
                gate_id = newdat["gateip_conf"].get(ids)

                if gate_id:
                    commands.append(f"/ip address {action} address={gate_id} interface={vrrp}{ids}\n")
                    print(f"Generate-info: created command for {action} address with address={gate_id} and interface={vrrp}{ids}.")
                else:print(f"Generate-error: not created command for {action} address for vrrp-id={ids} and interface={vrrp}{ids} (Can not to find gateway for this interface and vrrp-id).")

            with open(f"output/{output}", "w", encoding="utf-8") as f:
                f.writelines(commands)

        except Exception as e:
            raise Exception(e)

    def parser(self, interfaces: list, gateways: list) -> dict:
        try:
            data = {}

            for iface in interfaces:
                ifa = iface.split(';')
                data.setdefault(iface, {})
                data[iface]["ifa"] = ifa[0]
                data[iface]["vrrp"] = ifa[1]

            data.setdefault("gateip_conf", {})

            for gateway in gateways:
                ngate = gateway.split(';')
                data["gateip_conf"][ngate[1]] = ngate[0]

            return data
        except Exception as e:
            raise Exception(e)

    def verify(self, data: dict) -> bool:
        output = data.get("output")
        action = data.get("action")
        vrrp = data.get("vrrp_name")
        priority = data.get("priority")
        interfaces = data.get("interfaces")
        vrrp_ids = data.get("vrrp_ids")
        gateways = data.get("gateways")

        flag = True

        print("Json-info: output-data is correct.") if output else (print("Json-error: output-data is incorrect."), flag := False)
        print("Json-info: action-data is correct.") if action and (action == "add" or action == "set") else (print("Json-error: action-data is incorrect."), flag := False)
        print("Json-info: vrrp-data is correct.") if vrrp else (print("Json-error: vrrp-data is incorrect."), flag := False)
        print("Json-info: priority-data is correct.") if priority else (print("Json-error: priority-data is incorrect."), flag := False)
        print("Json-info: interfaces-data is correct.") if interfaces else (print("Json-error: interfaces-data is incorrect."), flag := False)
        print("Json-info: vrrp-ids-data is correct.") if vrrp_ids else (print("Json-error: vrrp-ids-data is incorrect."), flag := False)
        print("Json-info: gateways-data is correct.") if gateways else (print("Json-error: gateways-data is incorrect."), flag := False)

        return flag

if __name__ == "__main__":
    generate()()