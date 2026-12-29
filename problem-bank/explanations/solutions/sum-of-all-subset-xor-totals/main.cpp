#include <iostream>
#include <vector>
using namespace std;

int sumOfTotals(const vector<int>& nums) {
    //@ start
    int seen = 0;
    //@ collect
    for (int x : nums) seen |= x;
    //@ done
    return seen << (nums.size() - 1);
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
    cout << sumOfTotals(nums) << "\n";
//@ -
}
