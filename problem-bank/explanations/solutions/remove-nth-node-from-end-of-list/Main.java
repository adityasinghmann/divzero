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

    static Node removeFromEnd(Node head, int k) {
        //@ start
        Node dummy = new Node(0);
        dummy.next = head;
        Node slow = dummy, fast = dummy;
        //@ lead
        for (int i = 0; i < k; i++) fast = fast.next;
        while (fast.next != null) {
            //@ run
            slow = slow.next;
            fast = fast.next;
        //@ -
        }
        //@ remove
        slow.next = slow.next.next;
        //@ done
        return dummy.next;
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
        Node head = readList(in);
        int k = Integer.parseInt(in.readLine().trim());
        Node left = removeFromEnd(head, k);
        if (left != null) printList(left);
        else System.out.println("EMPTY");
    //@ -
    }
}
