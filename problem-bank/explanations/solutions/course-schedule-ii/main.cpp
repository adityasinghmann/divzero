#include <functional>
#include <iostream>
#include <queue>
#include <vector>
using namespace std;

vector<int> findOrder(int n, const vector<pair<int, int>>& rules) {
    //@ graph
    vector<vector<int>> opens(n);
    vector<int> missing(n, 0);
    for (auto [course, before] : rules) {
        opens[before].push_back(course);
        missing[course]++;
    }
    //@ ready
    priority_queue<int, vector<int>, greater<int>> ready;
    for (int course = 0; course < n; course++) {
        if (missing[course] == 0) ready.push(course);
    }
    vector<int> order;
    //@ take
    while (!ready.empty()) {
        int course = ready.top();
        ready.pop();
        order.push_back(course);
        //@ open
        for (int later : opens[course]) {
            missing[later]--;
            if (missing[later] == 0) ready.push(later);
        }
    //@ -
    }
    //@ done
    if ((int)order.size() < n) order.clear();
    return order;
//@ -
}

int main() {
    //@ io
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n, m;
    cin >> n >> m;
    vector<pair<int, int>> rules(m);
    for (auto& [a, b] : rules) cin >> a >> b;
    vector<int> order = findOrder(n, rules);
    if (order.empty()) cout << "EMPTY";
    for (int course : order) cout << course << " ";
    cout << "\n";
//@ -
}
