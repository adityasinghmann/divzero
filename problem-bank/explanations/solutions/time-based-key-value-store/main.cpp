#include <iostream>
#include <string>
#include <unordered_map>
#include <vector>
using namespace std;

struct Version {
    int time;
    string value;
};

vector<string> run(const vector<vector<string>>& ops) {
    //@ start
    unordered_map<string, vector<Version>> store;
    vector<string> out;
    for (const vector<string>& op : ops) {
        vector<Version>& versions = store[op[1]];
        if (op[0] == "set") {
            //@ set
            versions.push_back({stoi(op[3]), op[2]});
        //@ -
        } else {
            //@ get
            int time = stoi(op[2]);
            int low = 0, high = versions.size();
            while (low < high) {
                //@ half
                int mid = (low + high) / 2;
                if (versions[mid].time <= time) low = mid + 1;
                else high = mid;
            //@ -
            }
            //@ answer
            out.push_back(low == 0 ? "NONE" : versions[low - 1].value);
        //@ -
        }
    }
    //@ done
    return out;
//@ -
}

int main() {
    //@ io
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n;
    cin >> n;
    vector<vector<string>> ops(n);
    for (auto& op : ops) {
        string first;
        cin >> first;
        op.resize(first == "set" ? 4 : 3);
        op[0] = first;
        for (size_t i = 1; i < op.size(); i++) cin >> op[i];
    }
    for (const string& answer : run(ops)) cout << answer << "\n";
//@ -
}
