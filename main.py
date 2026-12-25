from pathlib import Path
import shutil
import requests
import os
import time
import subprocess




while True: 
    os.system("clear")
    print("Server Management")
    print("1. Create Server")
    print("2. Delete Server")
    print("3. Edit Server")
    print("4. Run server")

    choice = input("> ")

    if choice == "1":

        server_name = input("Enter Server Name:\n> ").strip()

        print("What kind of server do you want to create?")
        print("1. Java")
        print("2. Bedrock")

        server_type = input("> ")

        # Java
        if server_type == "1":

            print("What type of server do you want to use?")
            print("1. Official Minecraft Java")
            print("2. PaperMC")

            java_type = input("> ")

            if java_type == "1":
                version = input("Minecraft version:\n> ").strip()

                try:
                    manifest_response = requests.get(
                        "https://piston-meta.mojang.com/mc/game/version_manifest_v2.json",
                        timeout=15,
                    )
                    manifest_response.raise_for_status()
                    manifest = manifest_response.json()

                    version_entry = next(
                        (
                            item for item in manifest["versions"]
                            if item["id"] == version
                        ),
                        None,
                    )

                    if version_entry is None:
                        print(f"Unknown Minecraft version: {version}")
                    else:
                        metadata_response = requests.get(
                            version_entry["url"],
                            timeout=15,
                        )
                        metadata_response.raise_for_status()
                        server_download = (
                            metadata_response.json()
                            .get("downloads", {})
                            .get("server")
                        )

                        if server_download is None:
                            print(
                                f"No official server download is listed "
                                f"for {version}."
                            )
                        else:
                            server_path = (
                                Path("./MinecraftJavaServers") / server_name
                            )
                            number = 1

                            while server_path.exists():
                                server_path = (
                                    Path("./MinecraftJavaServers")
                                    / f"{server_name}-{number}"
                                )
                                number += 1

                            server_path.mkdir(parents=True)

                            download_response = requests.get(
                                server_download["url"],
                                timeout=120,
                            )
                            download_response.raise_for_status()

                            server_jar = server_path / "server.jar"
                            server_jar.write_bytes(download_response.content)
                            print(
                                f"Official Minecraft Java {version} "
                                f"downloaded."
                            )
                            print(f"Location: {server_jar}")

                except requests.RequestException as error:
                    print(f"Download error: {error}")

            elif java_type == "2":

                print("Pick a PaperMC type:")
                print("1. Paper")
                print("2. Purpur")
                print("3. Folia")

                papermc_type = input("> ")

                if papermc_type == "1":
                    server_software = "Paper"
                    project = "paper"
                    jar_name = "paper.jar"

                elif papermc_type == "2":
                    server_software = "Purpur"
                    project = "purpur"
                    jar_name = "purpur.jar"

                elif papermc_type == "3":
                    server_software = "Folia"
                    project = "folia"
                    jar_name = "folia.jar"

                else:
                    print("Invalid option.")
                    exit()

                version = input("Minecraft version:\n> ").strip()

                confirm = input(
                    f"Download {server_software} {version}? (y/n)\n> "
                ).lower()

                if confirm == "y":

                    server_path = Path("./MinecraftJavaServers") / server_name
                    number = 1

                    while server_path.exists():
                        server_path = Path(
                            "./MinecraftJavaServers"
                        ) / f"{server_name}-{number}"
                        number += 1

                    server_path.mkdir(parents=True)

                    print(f"Creating {server_path.name}...")
                    print(f"Checking {server_software} for {version}...")

                    headers = {
                        "User-Agent": "MinecraftNodeHostingService/0.1"
                    }

                    try:

                        # Paper and Folia
                        if project == "paper" or project == "folia":

                            url = (
                                f"https://fill.papermc.io/v3/projects/"
                                f"{project}/versions/{version}/builds"
                            )

                            response = requests.get(
                                url,
                                headers=headers,
                                timeout=15
                            )

                            if response.status_code != 200:
                                print(
                                    f"{server_software} request failed: "
                                    f"{response.status_code}"
                                )
                                exit()

                            builds = response.json()

                            stable = next(
                                (
                                    build for build in builds
                                    if build.get("channel") == "STABLE"
                                ),
                                None
                            )

                            if not stable:
                                print(
                                    f"No stable {server_software} "
                                    f"build found."
                                )
                                exit()

                            download_url = (
                                stable["downloads"]
                                ["server:default"]
                                ["url"]
                            )

                            print(
                                f"Downloading {server_software} "
                                f"build {stable['id']}..."
                            )

                        # Purpur
                        elif project == "purpur":

                            url = (
                                f"https://api.purpurmc.org/v2/"
                                f"purpur/{version}"
                            )

                            response = requests.get(
                                url,
                                timeout=15
                            )

                            if response.status_code != 200:
                                print(
                                    f"Purpur request failed: "
                                    f"{response.status_code}"
                                )
                                exit()

                            data = response.json()

                            build = data["builds"]["latest"]

                            download_url = (
                                f"https://api.purpurmc.org/v2/"
                                f"purpur/{version}/{build}/download"
                            )

                            print(
                                f"Downloading Purpur build {build}..."
                            )

                        response = requests.get(
                            download_url,
                            headers=headers,
                            timeout=120
                        )

                        if response.status_code == 200:

                            server_jar = server_path / jar_name
                            server_jar.write_bytes(response.content)

                            print(
                                f"{server_software} "
                                f"downloaded successfully."
                            )

                            print(
                                f"Location: {server_jar}"
                            )

                        else:

                            print(
                                f"Download failed: "
                                f"{response.status_code}"
                            )

                    except requests.RequestException as error:
                        print(f"Network error: {error}")

                else:
                    print("Download cancelled.")

            else:
                print("Invalid option.")

        # Bedrock
        elif server_type == "2":

            server_path = Path("./MinecraftBedrockServers") / server_name
            number = 1

            while server_path.exists():
                server_path = Path(
                    "./MinecraftBedrockServers"
                ) / f"{server_name}-{number}"
                number += 1

            server_path.mkdir(parents=True)

            print(
                f"Server '{server_path.name}' "
                f"created successfully."
            )

            print(
                "Bedrock downloading is not implemented yet."
                "Please place in your own server file."
            )

        else:
            print("Invalid server type.")

    elif choice == "2":
        print("Choice selected: Delete Server")
        print("Please state your server's name in order to delete it.")
        server_name = input("> ").strip()
        server_name_path = Path(server_name)

        if (
            not server_name
            or server_name in {".", ".."}
            or len(server_name_path.parts) != 1
        ):
            print("Invalid server name.")
            exit()

        server_paths = [
            Path("./MinecraftJavaServers") / server_name,
            Path("./MinecraftBedrockServers") / server_name,
        ]
        existing_servers = [
            server_path for server_path in server_paths if server_path.is_dir()
        ]

        if not existing_servers:
            print(f"No server named '{server_name}' was found.")
            exit()

        print(
            f"Please say your server's name again to confirm deletion: "
            f"{server_name}"
        )
        confirm_name = input("> ").strip()

        if confirm_name == server_name:
            if len(existing_servers) == 1:
                server_path = existing_servers[0]
            else:
                print("Multiple servers with that name were found.")
                print("1. Java")
                print("2. Bedrock")
                server_type = input("> ")

                if server_type == "1":
                    server_path = server_paths[0]
                elif server_type == "2":
                    server_path = server_paths[1]
                else:
                    print("Invalid option. Deletion cancelled.")
                    exit()

                if server_path not in existing_servers:
                    print("No server of that type was found. Deletion cancelled.")
                    exit()

            shutil.rmtree(server_path)
            print(f"Server '{server_name}' deleted successfully.")
        else:
            print("Deletion cancelled.")
    # EDIT SERVER
    elif choice == "3":
        # server name select
        print("Choice selected: Edit Server")
        print("Please state your server's name in order to edit it.")
        server_name = input("> ").strip()
        server_name_path = Path(server_name)
        # invalid server folder name.
        if (
            not server_name
            or server_name in {".", ".."}
            or len(server_name_path.parts) != 1
        ):
            print("Invalid server name.")
            exit()
        # server path ssh
        server_paths = [
            Path("./MinecraftJavaServers") / server_name,
            Path("./MinecraftBedrockServers") / server_name,
        ]
        existing_servers = [
            server_path for server_path in server_paths if server_path.is_dir()
        ]
        # server path ssh invalid.
        if not existing_servers:
            print(f"No server named '{server_name}' was found.")
            time.sleep(5)
        # one server was found
        if len(existing_servers) == 1:
            server_path = existing_servers[0]
        # many servers were found
        else:
            print("Multiple servers with that name were found.")
            print("1. Java")
            print("2. Bedrock")
            server_type = input("> ")
            # questionare list
            if server_type == "1":
                server_path = server_paths[0]
            elif server_type == "2":
                server_path = server_paths[1]
            else:
                print("Invalid option. Edit cancelled.")
                time.sleep(5)
            # invalid option return.
            if server_path not in existing_servers:
                print("No server of that type was found. Edit cancelled, returning to main.")
                time.sleep(5)
        # editing options.
        print("What would you like to edit?")
        print("1. Rename Server")
        print("2. Edit server properties.")
        edit_choice = input("> ").strip()

        if edit_choice == "1":
            print("What should the new folder name be?")
            new_server_name = input("> ").strip()
            new_server_name_path = Path(new_server_name)

            if (
                not new_server_name
                or new_server_name in {".", ".."}
                or len(new_server_name_path.parts) != 1
            ):
                print("Invalid new server name.")
                time.sleep(5)

            new_server_path = server_path.parent / new_server_name

            if new_server_path.exists():
                print(f"A server named '{new_server_name}' already exists.")
                time.sleep(5)

            server_path.rename(new_server_path)
            print(f"Server '{server_name}' renamed to '{new_server_name}'.")
        elif edit_choice == "2":
            print("This option is not available yet.")
        else:
            print("Invalid option. Edit cancelled.")
    elif choice == "4":
        print("What server are you running?")
        server_name = input("> ").strip()
        server_name_path = Path(server_name)

        if (
            not server_name
            or server_name in {".", ".."}
            or len(server_name_path.parts) != 1
        ):
            print("Invalid server name.")
            time.sleep()

        server_paths = [
            Path("./MinecraftJavaServers") / server_name,
            Path("./MinecraftBedrockServers") / server_name,
        ]
        existing_servers = [
            server_path for server_path in server_paths if server_path.is_dir()
        ]

        if not existing_servers:
            print(f"No server named '{server_name}' was found.")
            time.sleep(5)

        if len(existing_servers) == 1:
            server_path = existing_servers[0]
        else:
            print("Multiple servers with that name were found.")
            print("1. Java")
            print("2. Bedrock")
            server_type = input("> ")

            if server_type == "1":
                server_path = server_paths[0]
            elif server_type == "2":
                server_path = server_paths[1]
            else:
                print("Invalid option. Run cancelled.")
                time.sleep(5)

            if server_path not in existing_servers:
                print("No server of that type was found. Run cancelled.")
                time.sleep(5)

        if server_path.parent.name == "MinecraftJavaServers":
            eula_file = server_path / "eula.txt"

            try:
                if not eula_file.exists():
                    eula_file.write_text("eula=false\n", encoding="utf-8")
                    print(
                        f"Created {eula_file} with eula=false. "
                        "Review and accept the Minecraft EULA before running."
                    )

                eula_contents = eula_file.read_text(encoding="utf-8")
            except OSError as error:
                print(f"Could not read or create the EULA file: {error}")
                exit()

            print(f"Contents of {eula_file}:\n{eula_contents}")
            if not any(
                line.strip().lower() == "eula=true"
                for line in eula_contents.splitlines()
            ):
                print(
                    "The Minecraft EULA has not been accepted. "
                    "Set eula=true in eula.txt after reviewing the EULA."
                )
                

            jar_files = sorted(
                file for file in server_path.iterdir()
                if file.is_file() and file.suffix.lower() == ".jar"
            )
            

            if not jar_files:
                print(f"No runnable Java server jar was found in '{server_path}'.")
                exit()

            server_jar = jar_files[0]
            print(f"Starting Java server: {server_jar.name}")

            try:
                subprocess.run(
                    ["java", "-jar", server_jar.name],
                    cwd=str(server_path),
                    check=False,
                )
            except FileNotFoundError:
                print("Java is not installed or not available in PATH.")
        else:
            executable = None

            for candidate in sorted(server_path.iterdir()):
                if candidate.is_file() and candidate.suffix.lower() in {".exe", ".bat", ".sh"}:
                    executable = candidate
                    break

            if executable is None:
                print(f"No runnable Bedrock server executable was found in '{server_path}'.")
                exit()

            print(f"Starting Bedrock server: {executable.name}")

            try:
                subprocess.run(
                    [str(executable)],
                    cwd=str(server_path),
                    check=False,
                )
            except OSError as error:
                print(f"Could not start server: {error}")

    else:
        print("Invalid option.")

    time.sleep(5)
else:
    exit