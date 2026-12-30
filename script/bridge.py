from lib.core import cli, json_open

class generate:
    def __call__(self) -> None:
        try:
            commands = []

            cli()
            data = json_open(path="config/bridge_config.json")["bridge_config"]

            if not self.verify(data):
                return

            output = data.get("output")
            action = data.get("action")
            bridge = data.get("bridge_name")
            protocol = data.get("protocol")
            addr = data.get("ip")
            ports = data.get("ports")

            commands.append(f"/interface bridge {action} name={bridge} protocol-mode={protocol}\n")
            print(f"Generate-info: created command for {action} bridge with name={bridge} and protocol-mode={protocol}.")

            for port in ports:
                commands.append(f"/interface bridge port {action} bridge={bridge} interface={port}\n")
                print(f"Generate-info: created command for {action} bridge port with name={bridge} and interface={port}.")

            commands.append(f"/ip address {action} address={addr} interface={bridge}\n")
            print(f"Generate-info: created command for {action} ip address with interface={bridge}.")

            with open(f"output/{output}", "w", encoding="utf-8") as f:
                f.writelines(commands)

        except Exception as e:
            raise Exception(e)

    def verify(self, data: dict) -> bool:
        output = data.get("output")
        action = data.get("action")
        bridge = data.get("bridge_name")
        protocol = data.get("protocol")
        addr = data.get("ip")
        ports = data.get("ports")

        flag = True

        print("Json-info: output-data is correct.") if output else (print("Json-error: output-data is incorrect."), flag := False)
        print("Json-info: action-data is correct.") if action and (action == "add" or action == "set") else (print("Json-error: action-data is incorrect."), flag := False)
        print("Json-info: bridge-data is correct.") if bridge else (print("Json-error: bridge-data is incorrect."), flag := False)
        print("Json-info: protocol-data is correct.") if protocol else (print("Json-error: protocol-data is incorrect."), flag := False)
        print("Json-info: addr-data is correct.") if addr else (print("Json-error: addr-data is incorrect."), flag := False)
        print("Json-info: ports-data is correct.") if ports else (print("Json-error: ports-data is incorrect."), flag := False)

        return flag

if __name__ == "__main__":
    generate()()