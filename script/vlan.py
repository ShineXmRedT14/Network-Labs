from lib.core import cli, json_open

class generate:
    def __call__(self) -> None:
        try:
            commands = []

            cli()
            data = json_open(path="config/vlan_config.json")["vlan_config"]

            if not self.verify(data):
                return

            output = data.get("output")
            action = data.get("action")
            bridge = data.get("bridge_name")
            vlan = data.get("vlan_name")
            ports_untagged = data.get("ports").get("untagged")
            ports_tagged = data.get("ports").get("tagged")
            vlan_ids = data.get("vlan_ids")
            gateways = data.get("gateways")
            vlanf = data.get("vlan_filtering")

            newdat = self.parser(tagged=ports_tagged, untagged=ports_untagged, gateways=gateways)

            for ids in vlan_ids:
                trunks = []
                access = []

                for trunk in ports_tagged:
                    if newdat[trunk]["vlan"] == ids:
                        trunks.append(newdat[trunk]["port"])

                for acs in ports_untagged:
                    if newdat[acs]["vlan"] == ids:
                        access.append(newdat[acs]["port"])

                if trunks or access:
                    commands.append(f"/interface bridge vlan {action} bridge={bridge} tagged={','.join(trunks)} untagged={','.join(access)} vlan-ids={ids}\n")
                    print(f"Generate-info: created command for {action} bridge vlan with bridge={bridge}, tagged={trunks} untagged={access} and vlan-ids={ids}.")
                else:print(f"Generate-error: found 0 trunk ports and 0 access ports.")

            for ids in vlan_ids:
                commands.append(f"/interface vlan {action} interface={bridge} name={vlan}{ids} vlan-id={ids}\n")
                print(f"Generate-info: created command for {action} vlan with interface={bridge}, name={vlan}{ids} and vlan-id={ids}.")

                gate_id = newdat["gateip_conf"].get(ids)

                if gate_id:
                    commands.append(f"/ip address {action} address={gate_id} interface={vlan}{ids}\n")
                    print(f"Generate-info: created command for {action} address with address={gate_id} and interface={vlan}{ids}.")
                else:print(f"Generate-error: not created command for {action} address for vlan-id={ids} and interface={vlan}{ids} (Can not to find gateway for this interface and vlan-id).")

            if vlanf == True or vlanf == False:
                commands.append(f"/interface bridge set {bridge} vlan-filtering=yes\n")
                print(f"Generate-info: created command for set vlan-filtering to bridge={bridge}.")

            with open(f"output/{output}", "w", encoding="utf-8") as f:
                f.writelines(commands)

        except Exception as e:
            raise Exception(e)

    def parser(self, tagged: list, untagged: list, gateways: list) -> dict:
        try:
            data = {}

            for port in tagged:
                ntag = port.split(';')
                data.setdefault(port, {})
                data[port]["port"] = ntag[0]
                data[port]["vlan"] = ntag[1]

            for port in untagged:
                ntag = port.split(';')
                data.setdefault(port, {})
                data[port]["port"] = ntag[0]
                data[port]["vlan"] = ntag[1]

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
        bridge = data.get("bridge_name")
        vlan = data.get("vlan_name")
        ports_untagged = data.get("ports").get("untagged")
        ports_tagged = data.get("ports").get("tagged")
        vlan_ids = data.get("vlan_ids")
        gateways = data.get("gateways")
        vlanf = data.get("vlan_filtering")

        flag = True

        print("Json-info: output-data is correct.") if output else (print("Json-error: output-data is incorrect."), flag := False)
        print("Json-info: action-data is correct.") if action and (action == "add" or action == "set") else (print("Json-error: action-data is incorrect."), flag := False)
        print("Json-info: bridge-data is correct.") if bridge else (print("Json-error: bridge-data is incorrect."), flag := False)
        print("Json-info: vlan-data is correct.") if vlan else (print("Json-error: vlan-data is incorrect."), flag := False)
        print("Json-info: ports-untagged-data is correct.") if ports_untagged else (print("Json-error: ports-untagged-data is incorrect."), flag := False)
        print("Json-info: ports-tagged-data is correct.") if ports_tagged else (print("Json-error: ports-tagged-data is incorrect."), flag := False)
        print("Json-info: vlan-ids-data is correct.") if vlan_ids else (print("Json-error: vlan-ids-data is incorrect."), flag := False)
        print("Json-info: gateways-data is correct.") if gateways else (print("Json-error: gateways-data is incorrect."), flag := False)
        print("Json-info: vlan-filtering-data is correct.") if vlanf else (print("Json-error: vlan-filtering-data is incorrect."), flag := False)

        return flag

if __name__ == "__main__":
    generate()()