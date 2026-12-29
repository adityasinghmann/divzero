#include <algorithm>
#include <iostream>
#include <unordered_map>
#include <vector>
using namespace std;

vector<int> topK(const vector<int>& nums, int k) {
    //@ count
    unordered_map<int, int> count;
    for (int x : nums) count[x]++;
    //@ rank
    vector<pair<int, int>> ranking;
    for (auto [x, times] : count) ranking.push_back({-times, x});
    sort(ranking.begin(), ranking.end());
    //@ take
    vector<int> top;
    for (int i = 0; i < k; i++) top.push_back(ranking[i].second);
    return top;
//@ -
}

int main() {
    //@ io
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n;
    cin >> n;
    vector<int> nums(n);
    for (int& x : nums) cin >> x;
    int k;
    cin >> k;
    for (int x : topK(nums, k)) cout << x << " ";
    cout << "\n";
//@ -
}
