#include <iostream>
#include <unordered_map>
#include <vector>
using namespace std;

long long countSubarrays(const vector<int>& nums, int k) {
    //@ start
    unordered_map<int, int> seen = {{0, 1}};
    int sum = 0;
    long long total = 0;
    for (int x : nums) {
        //@ look
        sum += x;
        auto before = seen.find(sum - k);
        if (before != seen.end()) total += before->second;
        //@ add
        seen[sum]++;
    //@ -
    }
    //@ done
    return total;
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
    cout << countSubarrays(nums, k) << "\n";
//@ -
}
