import json, urllib.request, urllib.parse
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131 Safari/537.36", "content-type": "application/json", "x-psn-store-locale-override": "tr-tr"}
V = 'df5c14f5-e4cd-11f1-acfb-7aaf57713233'; X = '7bbceafe-bfa8-11ee-b375-5e45f4e139ac'
def q(query, var):
    body = json.dumps({"operationName": "getView", "query": query, "variables": var}).encode()
    for u in ('https://web.np.playstation.com/api/graphql/v1/op', 'https://web.np.playstation.com/api/graphql/v1'):
        try:
            r = urllib.request.urlopen(urllib.request.Request(u, data=body, headers=UA), timeout=30).read().decode()
        except urllib.error.HTTPError as e: r = 'HTTP %s %s' % (e.code, e.read().decode()[:600])
        except Exception as e: r = str(e)
        print('POST', u, r[:2500])
Q1 = "query getView($viewId: ID!, $experienceId: String!) { emsViewRetrieve(experienceId: $experienceId, viewId: $viewId) { __typename ... on EMSView { id type components { __typename id } } ... on EMSViewCollection { id childViews { __typename id components { __typename id } } } } }"
q(Q1, {"viewId": V, "experienceId": X})
# GET style with query text
u = 'https://web.np.playstation.com/api/graphql/v1/op?operationName=getView&query=%s&variables=%s' % (urllib.parse.quote(Q1), urllib.parse.quote(json.dumps({"viewId": V, "experienceId": X})))
try: print('GET', urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=30).read().decode()[:2500])
except urllib.error.HTTPError as e: print('GET HTTP', e.code, e.read().decode()[:600])
