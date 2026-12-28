#include <algorithm>
#include <iostream>
#include <string>
#include <unordered_map>
#include <vector>
using namespace std;

vector<string> itinerary(vector<pair<string, string>> tickets) {
    //@ sort
    sort(tickets.rbegin(), tickets.rend());
    unordered_map<string, vector<string>> flights;
    for (auto& [from, to] : tickets) flights[from].push_back(to);
    vector<string> path = {"JFK"}, route;
    //@ look
    while (!path.empty()) {
        vector<string>& next = flights[path.back()];
        //@ fly
        if (!next.empty()) {
            path.push_back(next.back());
            next.pop_back();
        //@ stuck
        } else {
            route.push_back(path.back());
            path.pop_back();
        }
    //@ -
    }
    //@ done
    reverse(route.begin(), route.end());
    return route;
//@ -
}

int main() {
    //@ io
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n;
    cin >> n;
    vector<pair<string, string>> tickets(n);
    for (auto& [from, to] : tickets) cin >> from >> to;
    for (const string& airport : itinerary(tickets)) cout << airport << " ";
    cout << "\n";
//@ -
}
