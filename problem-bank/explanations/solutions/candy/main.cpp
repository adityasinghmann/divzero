#include <algorithm>
#include <iostream>
#include <numeric>
#include <vector>
using namespace std;

long long fewestCandies(const vector<int>& ratings) {
    //@ start
    int n = ratings.size();
    vector<int> candies(n, 1);
    //@ left
    for (int i = 1; i < n; i++) {
        if (ratings[i] > ratings[i - 1]) candies[i] = candies[i - 1] + 1;
    }
    //@ right
    for (int i = n - 2; i >= 0; i--) {
        if (ratings[i] <= ratings[i + 1]) continue;
        candies[i] = max(candies[i], candies[i + 1] + 1);
    }
    //@ done
    return accumulate(candies.begin(), candies.end(), 0LL);
//@ -
}

int main() {
    //@ io
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n;
    cin >> n;
    vector<int> ratings(n);
    for (int& x : ratings) cin >> x;
    cout << fewestCandies(ratings) << "\n";
//@ -
}
