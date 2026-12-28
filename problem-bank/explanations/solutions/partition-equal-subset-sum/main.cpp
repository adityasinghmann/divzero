#include <algorithm>
#include <iostream>
#include <string>
#include <vector>
using namespace std;

bool canSplit(const vector<int>& nums) {
    //@ half
    int total = 0;
    for (int x : nums) total += x;
    if (total % 2 == 1) return false;
    int half = total / 2;
    //@ start
    int n = nums.size();
    vector<vector<char>> can(n + 1, vector<char>(half + 1, false));
    can[0][0] = true;
    //@ item
    for (int i = 1; i <= n; i++) {
        int x = nums[i - 1];
        //@ sum
        for (int s = 0; s <= half; s++) {
            //@ leave
            can[i][s] = can[i - 1][s];
            //@ take
            if (x <= s && can[i - 1][s - x]) {
                can[i][s] = true;
            }
        //@ -
        }
    }
    //@ done
    return can[n][half];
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
    cout << (canSplit(nums) ? "true" : "false") << "\n";
//@ -
}
