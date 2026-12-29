#include <iostream>
using namespace std;

struct Node {
    int val;
    Node* next = nullptr;
};

Node* removeFromEnd(Node* head, int k) {
    //@ start
    Node dummy{0, head};
    Node *slow = &dummy, *fast = &dummy;
    //@ lead
    for (int i = 0; i < k; i++) fast = fast->next;
    while (fast->next) {
        //@ run
        slow = slow->next;
        fast = fast->next;
    //@ -
    }
    //@ remove
    slow->next = slow->next->next;
    //@ done
    return dummy.next;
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

//@ io
void printList(Node* node) {
    for (; node; node = node->next) cout << node->val << " ";
    cout << "\n";
}
//@ -

int main() {
    //@ io
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    Node* head = readList();
    int k;
    cin >> k;
    Node* left = removeFromEnd(head, k);
    if (left) printList(left);
    else cout << "EMPTY\n";
//@ -
}
