import java.io.*;
import java.util.*;

public class Main {
    static class Node {
        int val;
        Node next;

        Node(int val) {
            this.val = val;
        }
    }

    static Node reorder(Node head) {
        //@ start
        Node slow = head, fast = head;
        while (fast.next != null && fast.next.next != null) {
            //@ middle
            slow = slow.next;
            fast = fast.next.next;
        //@ -
        }
        //@ cut
        Node prev = null, cur = slow.next;
        slow.next = null;
        while (cur != null) {
            //@ turn
            Node after = cur.next;
            cur.next = prev;
            prev = cur;
            cur = after;
        //@ -
        }
        //@ zip
        Node a = head, b = prev;
        while (b != null) {
            //@ weave
            Node nextA = a.next, nextB = b.next;
            a.next = b;
            b.next = nextA;
            a = nextA;
            b = nextB;
        //@ -
        }
        //@ done
        return head;
    //@ -
    }

    //@ io
    static Node readList(BufferedReader in) throws IOException {
        int n = Integer.parseInt(in.readLine().trim());
        StringTokenizer tokens = new StringTokenizer(in.readLine());
        Node start = new Node(0), tail = start;
        for (int i = 0; i < n; i++) {
            tail.next = new Node(Integer.parseInt(tokens.nextToken()));
            tail = tail.next;
        }
        return start.next;
    }
    //@ -

    //@ io
    static void printList(Node node) {
        StringBuilder out = new StringBuilder();
        for (; node != null; node = node.next) out.append(node.val).append(" ");
        System.out.println(out);
    }
    //@ -

    public static void main(String[] args) throws IOException {
        //@ io
        BufferedReader in = new BufferedReader(new InputStreamReader(System.in));
        printList(reorder(readList(in)));
    //@ -
    }
}
