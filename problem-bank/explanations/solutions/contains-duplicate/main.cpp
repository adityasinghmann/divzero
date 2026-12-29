#include <iostream>
#include <unordered_set>
#include <vector>
using namespace std;

bool hasDuplicate(const vector<int>& nums) {
    //@ start
    unordered_set<int> seen;
    for (int x : nums) {
        //@ check
        if (seen.count(x)) return true;
        //@ add
        seen.insert(x);
    //@ -
    }
    //@ done
    return false;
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
    cout << (hasDuplicate(nums) ? "true" : "false") << "\n";
//@ -
}
