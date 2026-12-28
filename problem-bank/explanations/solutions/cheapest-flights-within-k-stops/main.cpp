#include <iostream>
#include <vector>
using namespace std;

struct Edge {
    int from, to, w;
};

int cheapest(int n, const vector<Edge>& flights, int src, int dst, int k) {
    //@ start
    const int NEVER = 1e9;
    vector<int> cost(n, NEVER);
    cost[src] = 0;
    //@ round
    for (int flight = 1; flight <= k + 1; flight++) {
        vector<int> next = cost;
        //@ fly
        for (auto [a, b, price] : flights) {
            if (cost[a] + price < next[b]) next[b] = cost[a] + price;
        }
        //@ finish
        cost = next;
    //@ -
    }
    //@ done
    return cost[dst] < NEVER ? cost[dst] : -1;
//@ -
}

int main() {
    //@ io
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n, m;
    cin >> n >> m;
    vector<Edge> flights(m);
    for (auto& [from, to, w] : flights) cin >> from >> to >> w;
    int src, dst, k;
    cin >> src >> dst >> k;
    cout << cheapest(n, flights, src, dst, k) << "\n";
//@ -
}
