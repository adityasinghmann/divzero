#include <iostream>
#include <vector>
using namespace std;

vector<vector<int>> cornerSums(const vector<vector<int>>& matrix) {
    //@ table
    int rows = matrix.size(), cols = matrix[0].size();
    vector<vector<int>> sum(rows + 1, vector<int>(cols + 1, 0));
    //@ walk
    for (int r = 0; r < rows; r++) {
        for (int c = 0; c < cols; c++) {
            //@ fill
            int both = sum[r][c + 1] + sum[r + 1][c] - sum[r][c];
            sum[r + 1][c + 1] = matrix[r][c] + both;
        //@ -
        }
    }
    //@ ready
    return sum;
//@ -
}

int ask(const vector<vector<int>>& sum, int r1, int c1, int r2, int c2) {
    //@ ask
    int all = sum[r2 + 1][c2 + 1];
    int above = sum[r1][c2 + 1], left = sum[r2 + 1][c1], corner = sum[r1][c1];
    return all - above - left + corner;
//@ -
}

int main() {
    //@ io
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int rows, cols;
    cin >> rows >> cols;
    vector<vector<int>> matrix(rows, vector<int>(cols));
    for (auto& row : matrix) {
        for (int& cell : row) cin >> cell;
    }
    vector<vector<int>> sum = cornerSums(matrix);
    int queries, r1, c1, r2, c2;
    cin >> queries;
    while (cin >> r1 >> c1 >> r2 >> c2) cout << ask(sum, r1, c1, r2, c2) << "\n";
//@ -
}
