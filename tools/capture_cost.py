"""Export resource-group billing without publishing subscription identifiers."""
import argparse
import json
import subprocess
import tempfile
from datetime import datetime, timezone
from pathlib import Path


def capture(group, output):
    request = {'type': 'ActualCost', 'timeframe': 'MonthToDate', 'dataset': {
        'granularity': 'Daily', 'aggregation': {'totalCost': {'name': 'PreTaxCost', 'function': 'Sum'}},
        'grouping': [{'type': 'Dimension', 'name': 'ServiceName'}]}}
    scope = subprocess.check_output(['az', 'group', 'show', '-n', group, '--query', 'id', '-o', 'tsv'], text=True).strip()
    with tempfile.TemporaryDirectory(prefix='art-cost-') as temporary:
        body = Path(temporary) / 'query.json'; body.write_text(json.dumps(request))
        url = 'https://management.azure.com' + scope + '/providers/Microsoft.CostManagement/query?api-version=2025-03-01'
        response = json.loads(subprocess.check_output(['az','rest','--method','post','--url',url,
                                                       '--body','@'+str(body),'-o','json'], text=True))['properties']
    if response.get('nextLink'):
        raise RuntimeError('Billing query is paginated; collect all pages before reporting a total')
    result = {'captured_utc': datetime.now(timezone.utc).isoformat(), 'scope': group,
              'type': request['type'], 'timeframe': request['timeframe'], 'request': request,
              'columns': response['columns'], 'rows': response['rows'],
              'limitation': 'Billing data may be delayed; empty rows do not establish zero incurred cost.'}
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(result, indent=2)+'\n')
    print(f'Saved {len(response["rows"])} billing rows to {output}; see the recorded currency and date.')


if __name__ == '__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--resource-group', default='rg-art-coursework')
    parser.add_argument('--output', type=Path, default=Path('reports/azure-cost-query.json'))
    args=parser.parse_args()
    capture(args.resource_group,args.output)
