#include <iostream>
using namespace std;

struct Node {
    int val;
    Node* next = nullptr;
};

Node* add(Node* a, Node* b) {
    //@ start
    Node dummy{0};
    Node* tail = &dummy;
    int carry = 0;
    while (a || b || carry) {
        //@ add
        int total = (a ? a->val : 0) + (b ? b->val : 0) + carry;
        //@ write
        tail->next = new Node{total % 10};
        tail = tail->next;
        carry = total / 10;
        //@ step
        if (a) a = a->next;
        if (b) b = b->next;
    //@ -
    }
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
    Node *a = readList(), *b = readList();
    printList(add(a, b));
//@ -
}
