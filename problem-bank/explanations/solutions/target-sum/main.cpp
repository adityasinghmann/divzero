#include <cstdlib>
#include <iostream>
#include <string>
#include <vector>
using namespace std;

long long countSigns(const vector<int>& nums, int target) {
    //@ goal
    int total = 0;
    for (int x : nums) total += x;
    if (abs(target) > total || (total + target) % 2 != 0) return 0;
    int goal = (total + target) / 2;
    //@ start
    int n = nums.size();
    vector<vector<long long>> ways(n + 1, vector<long long>(goal + 1, 0));
    ways[0][0] = 1;
    //@ item
    for (int i = 1; i <= n; i++) {
        int x = nums[i - 1];
        //@ sum
        for (int s = 0; s <= goal; s++) {
            //@ minus
            ways[i][s] = ways[i - 1][s];
            //@ plus
            if (x <= s) {
                ways[i][s] += ways[i - 1][s - x];
            }
        //@ -
        }
    }
    //@ done
    return ways[n][goal];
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
    int target;
    cin >> target;
    cout << countSigns(nums, target) << "\n";
//@ -
}
