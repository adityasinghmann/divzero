#include <iostream>
#include <string>
using namespace std;

struct Node {
    int val;
    Node* next = nullptr;
};

Node* cycleStart(Node* head) {
    //@ start
    Node *slow = head, *fast = head;
    while (fast && fast->next) {
        //@ run
        slow = slow->next;
        fast = fast->next->next;
        //@ meet
        if (slow == fast) {
            Node* finder = head;
            while (finder != slow) {
                //@ walk
                finder = finder->next;
                slow = slow->next;
            //@ -
            }
            //@ found
            return finder;
        }
    //@ -
    }
    //@ none
    return nullptr;
//@ -
}

//@ io
Node* readList() {
    int n;
    cin >> n;
    Node start{0}, *tail = &start;
    for (int i = 0; i < n; i++) {
        int x;
        cin >> x;
        tail = tail->next = new Node{x};
    }
    return start.next;
}
//@ -

int main() {
    //@ io
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    Node* head = readList();
    int pos;
    cin >> pos;
    if (pos >= 0) {
        Node *target = head, *last = head;
        for (int i = 0; i < pos; i++) target = target->next;
        while (last->next) last = last->next;
        last->next = target;
    }
    Node* start = cycleStart(head);
    cout << (start ? to_string(start->val) : "NONE") << "\n";
//@ -
}
