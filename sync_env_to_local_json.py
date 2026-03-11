import argparse
import json
from argparse import Namespace

import dotenv

default_local_settings = {
    "IsEncrypted": False,
    "Values": {
        "FUNCTIONS_WORKER_RUNTIME": "python",
        "AzureWebJobsStorage": "UseDevelopmentStorage:true",
    },
}


def setup_arg_parser(parser: argparse.ArgumentParser) -> Namespace:
    """Configure and parse CLI arguments for the sync script.

    Args:
        parser: An ArgumentParser instance to attach arguments to.

    Returns:
        Parsed arguments as a Namespace object.
    """
    parser.add_argument(
        "--local",
        default="local.settings.json",
        help="The filename of your azure local settings file. Defaults to local.setting.json",
    )
    parser.add_argument(
        "--create-on-fail",
        action="store_true",
        default=False,
        help="Creates the local.settings file if it doesn't exist",
    )
    parser.add_argument("--env", default=None, help="Specify the name of the env file")
    parser.add_argument(
        "--overwrite",
        "-o",
        action="store_true",
        default=False,
        help="Overwrites values if they already exist in the settings file",
    )
    args = parser.parse_args()
    return args


def main():
    """Sync .env variables into an Azure Functions local.settings.json file.

    Reads key-value pairs from a .env file and adds them to the Values block
    of local.settings.json. Existing keys are skipped unless --overwrite is set.
    If the settings file is missing, --create-on-fail will initialise it with
    default Azure Functions values before syncing.
    """
    parser = argparse.ArgumentParser(
        description="Syncs .env variables to local.settings.json Azure settings file"
    )
    parser_args = setup_arg_parser(parser=parser)
    default_env = ".env" if not parser_args.env else parser_args.env

    found_dotenv = dotenv.find_dotenv(default_env)
    if not found_dotenv:
        print("Failed to find env file. Aborting")
        return
    dotenv.load_dotenv(found_dotenv)

    try:
        with open(parser_args.local, "r", encoding="utf-8") as local_fp:
            local_settings = json.load(local_fp)
    except FileNotFoundError:
        print("Failed to open file: %s", parser_args.local)
        if not parser_args.create_on_fail:
            return
        print("Using fallback Azure settings")
        local_settings = default_local_settings

    env_values = {
        k: v for k, v in dotenv.dotenv_values(found_dotenv).items() if v is not None
    }

    if parser_args.overwrite:
        local_settings["Values"].update(env_values)
    else:
        for k, v in env_values.items():
            if k not in local_settings["Values"]:
                local_settings["Values"][k] = v

    with open(parser_args.local, "w", encoding="utf-8") as local_fp:
        json.dump(local_settings, local_fp, indent=2)

    print("Synced %d values to %s", len(env_values), parser_args.local)


if __name__ == "__main__":
    main()
