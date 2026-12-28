#include <iostream>
#include <vector>
using namespace std;

//@ find
int find(vector<int>& parent, int x) {
    while (parent[x] != x) {
        parent[x] = parent[parent[x]];
        x = parent[x];
    }
    return x;
}
//@ -

int countProvinces(const vector<vector<int>>& linked) {
    //@ start
    int n = linked.size(), groups = n;
    vector<int> parent(n);
    for (int city = 0; city < n; city++) parent[city] = city;
    //@ look
    for (int i = 0; i < n; i++) {
        for (int j = 0; j < i; j++) {
            if (linked[i][j] == 0) continue;
            //@ join
            int a = find(parent, i), b = find(parent, j);
            if (a != b) {
                parent[a] = b;
                groups--;
            }
        //@ -
        }
    }
    //@ done
    return groups;
//@ -
}

int main() {
    //@ io
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int rows, cols;
    cin >> rows >> cols;
    vector<vector<int>> linked(rows, vector<int>(cols));
    for (auto& row : linked) {
        for (int& cell : row) cin >> cell;
    }
    cout << countProvinces(linked) << "\n";
//@ -
}
