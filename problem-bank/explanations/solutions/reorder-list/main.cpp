#include <iostream>
using namespace std;

struct Node {
    int val;
    Node* next = nullptr;
};

Node* reorder(Node* head) {
    //@ start
    Node *slow = head, *fast = head;
    while (fast->next && fast->next->next) {
        //@ middle
        slow = slow->next;
        fast = fast->next->next;
    //@ -
    }
    //@ cut
    Node *prev = nullptr, *cur = slow->next;
    slow->next = nullptr;
    while (cur) {
        //@ turn
        Node* after = cur->next;
        cur->next = prev;
        prev = cur;
        cur = after;
    //@ -
    }
    //@ zip
    Node *a = head, *b = prev;
    while (b) {
        //@ weave
        Node *nextA = a->next, *nextB = b->next;
        a->next = b;
        b->next = nextA;
        a = nextA;
        b = nextB;
    //@ -
    }
    //@ done
    return head;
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
    printList(reorder(readList()));
//@ -
}
