"""Read-only subscription/AML quota check before workspace or compute creation."""
import argparse
import json
import re
import subprocess


def azure_json(arguments):
    result = subprocess.run(["az", *arguments, "--output", "json", "--only-show-errors"], check=True,
                            capture_output=True, text=True)
    return json.loads(result.stdout)


def preflight(region):
    account = azure_json(["account", "show"])
    subscription = account["id"]
    print(f'Subscription: {account["name"]}; state: {account["state"]}; region: {region}', flush=True)
    if account["state"].lower() != "enabled":
        raise SystemExit("The selected subscription is not enabled. Check its state in Azure before continuing.")
    provider = azure_json(["provider", "show", "--namespace", "Microsoft.MachineLearningServices"])
    registration = provider.get("registrationState", "Unknown")
    print(f"Machine Learning provider: {registration}", flush=True)
    if registration.lower() != "registered":
        raise SystemExit(
            "Machine Learning provider registration is incomplete. Run:\n"
            "az provider register --namespace Microsoft.MachineLearningServices --wait\n"
            "Then rerun this read-only preflight."
        )
    url = (f"https://management.azure.com/subscriptions/{subscription}/providers/"
           f"Microsoft.MachineLearningServices/locations/{region}/usages?api-version=2025-12-01")
    response = azure_json(["rest", "--method", "get", "--url", url])
    relevant = []
    for item in response.get("value", []):
        names = item["name"]
        name = names.get("localizedValue") or names["value"]
        search_name = (names.get("value", "") + " " + name).lower()
        item_type = item.get("type", "").lower()
        regional = item_type == "microsoft.machinelearningservices/dedicatedcores/usages"
        family = "dsv2" in search_name and item_type.endswith("/vmfamily/usages")
        if regional or family:
            used, limit = item["currentValue"], item["limit"]
            relevant.append({"name": name, "used": used, "limit": limit, "available": limit - used})
    print(json.dumps({"region": region, "required_vcpus_for_two_DS2_v2_nodes": 4, "quota": relevant}, indent=2))
    print("Read-only check: no Azure resources created. Confirm credit balance/expiry and regional VM availability separately.")
    if len(relevant) < 2:
        raise SystemExit("Expected AML regional and DSv2-family quotas were not both returned; inspect Azure ML quota page.")
    if any(r["available"] < 4 for r in relevant):
        raise SystemExit("Insufficient quota for two DS2_v2 nodes. Choose another region or request an increase.")


def failure_message(error):
    detail = error.stderr or str(error)
    lower = detail.lower()
    if "subscriptionnotfounderror" in lower or "is not found in quota service" in lower:
        return (
            "Azure's ML quota service has no record for this subscription yet.\n"
            "This does not establish that your CPU quota is zero.\n"
            "Check service registration with:\n"
            "az provider register --namespace Microsoft.MachineLearningServices --wait\n"
            "az provider register --namespace Microsoft.Quota --wait\n"
            "Then retry after registration has completed. If the same error persists,\n"
            "contact Azure support about Machine Learning quota-service onboarding;\n"
            "request 4 dedicated regional vCPUs and 4 DSv2-family vCPUs in the selected region.\n"
            "No compute resources have been created by this preflight."
        )
    if any(marker in lower for marker in ("name resolution", "failed to resolve", "nameresolutionerror")):
        return "Cannot reach Azure because DNS/network access failed. Run this check in a terminal with Azure connectivity."
    # Avoid echoing subscription/user identifiers from a long nested Azure error.
    cleaned = re.sub(r"\b[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}\b", "<id>", detail, flags=re.I)
    return cleaned.strip()[:1200] + "\nAzure preflight failed. Check the Azure error above before continuing."


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--region", default="westeurope")
    a = p.parse_args()
    try:
        preflight(a.region)
    except subprocess.CalledProcessError as error:
        raise SystemExit(failure_message(error)) from None
