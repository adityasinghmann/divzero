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

    static Node add(Node a, Node b) {
        //@ start
        Node dummy = new Node(0);
        Node tail = dummy;
        int carry = 0;
        while (a != null || b != null || carry > 0) {
            //@ add
            int total = (a != null ? a.val : 0) + (b != null ? b.val : 0) + carry;
            //@ write
            tail.next = new Node(total % 10);
            tail = tail.next;
            carry = total / 10;
            //@ step
            if (a != null) a = a.next;
            if (b != null) b = b.next;
        //@ -
        }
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
        Node a = readList(in), b = readList(in);
        printList(add(a, b));
    //@ -
    }
}
