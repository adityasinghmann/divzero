#include <algorithm>
#include <iostream>
#include <string>
#include <vector>
using namespace std;

int mostCoins(const vector<int>& nums) {
    //@ border
    vector<int> a = {1};
    a.insert(a.end(), nums.begin(), nums.end());
    a.push_back(1);
    int n = a.size();
    vector<vector<int>> best(n, vector<int>(n, 0));
    //@ gap
    for (int width = 2; width < n; width++) {
        for (int l = 0; l + width < n; l++) {
            int r = l + width;
            //@ last
            for (int k = l + 1; k < r; k++) {
                int coins = best[l][k] + a[l] * a[k] * a[r] + best[k][r];
                best[l][r] = max(best[l][r], coins);
            }
        //@ -
        }
    }
    //@ done
    return best[0][n - 1];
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
    cout << mostCoins(nums) << "\n";
//@ -
}
