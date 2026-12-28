#include <algorithm>
#include <iostream>
#include <string>
#include <vector>
using namespace std;

bool firstCanWin(const vector<int>& nums) {
    //@ single
    int n = nums.size();
    vector<vector<int>> lead(n, vector<int>(n, 0));
    for (int i = 0; i < n; i++) lead[i][i] = nums[i];
    //@ cells
    for (int l = n - 1; l >= 0; l--) {
        for (int r = l + 1; r < n; r++) {
            //@ choose
            int takeLeft = nums[l] - lead[l + 1][r];
            int takeRight = nums[r] - lead[l][r - 1];
            lead[l][r] = max(takeLeft, takeRight);
        //@ -
        }
    }
    //@ done
    return lead[0][n - 1] >= 0;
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
    cout << (firstCanWin(nums) ? "true" : "false") << "\n";
//@ -
}
