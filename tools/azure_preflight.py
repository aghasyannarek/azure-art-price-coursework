"""Read-only subscription/AML quota check before workspace or compute creation."""
import argparse
import json
import subprocess


def azure_json(arguments):
    result = subprocess.run(["az", *arguments, "--output", "json", "--only-show-errors"], check=True,
                            capture_output=True, text=True)
    return json.loads(result.stdout)


def preflight(region):
    account = azure_json(["account", "show"])
    subscription = account["id"]
    print(f'Subscription: {account["name"]}; state: {account["state"]}; region: {region}', flush=True)
    url = (f"https://management.azure.com/subscriptions/{subscription}/providers/"
           f"Microsoft.MachineLearningServices/locations/{region}/usages?api-version=2025-12-01")
    response = azure_json(["rest", "--method", "get", "--url", url])
    relevant = []
    for item in response.get("value", []):
        name = item["name"].get("localizedValue") or item["name"]["value"]
        item_type = item.get("type", "").lower()
        if "total cluster dedicated regional" in name.lower() or ("dsv2" in name.lower() and item_type.endswith("/vmfamily/usages")):
            used, limit = item["currentValue"], item["limit"]
            relevant.append({"name": name, "used": used, "limit": limit, "available": limit - used})
    print(json.dumps({"region": region, "required_vcpus_for_two_DS2_v2_nodes": 4, "quota": relevant}, indent=2))
    print("Read-only check: no Azure resources created. Confirm credit balance/expiry and regional VM availability separately.")
    if len(relevant) < 2:
        raise SystemExit("Expected AML regional and DSv2-family quotas were not both returned; inspect Azure ML quota page.")
    if any(r["available"] < 4 for r in relevant):
        raise SystemExit("Insufficient quota for two DS2_v2 nodes. Choose another region or request an increase.")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--region", default="westeurope")
    a = p.parse_args()
    try:
        preflight(a.region)
    except subprocess.CalledProcessError as error:
        print(error.stderr.strip())
        raise SystemExit("Azure preflight failed. Check az login, permissions, provider registration and connectivity.") from None
