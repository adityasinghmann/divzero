import java.io.*;
import java.util.*;

public class Main {
    static class Node {
        int val;
        Node left, right;

        Node(int val) {
            this.val = val;
        }
    }

    static List<List<Integer>> columns(Node root) {
        //@ start
        Map<Integer, List<Integer>> lines = new TreeMap<>();
        Queue<Node> waiting = new ArrayDeque<>();
        Queue<Integer> places = new ArrayDeque<>();
        waiting.add(root);
        places.add(0);
        //@ take
        while (!waiting.isEmpty()) {
            Node node = waiting.remove();
            int column = places.remove();
            lines.computeIfAbsent(column, c -> new ArrayList<>()).add(node.val);
            if (node.left != null) {
                waiting.add(node.left);
                places.add(column - 1);
            }
            if (node.right != null) {
                waiting.add(node.right);
                places.add(column + 1);
            }
        }
        //@ done
        return new ArrayList<>(lines.values());
    //@ -
    }

    //@ io
    static Node readTree(BufferedReader in) throws IOException {
        int n = Integer.parseInt(in.readLine().trim());
        StringTokenizer tokens = new StringTokenizer(in.readLine());
        List<Node> parents = new ArrayList<>();
        for (int i = 0; i < n; i++) {
            String token = tokens.nextToken();
            Node node = token.equals("null") ? null : new Node(Integer.parseInt(token));
            if (i > 0) {
                Node parent = parents.get((i - 1) / 2);
                if (i % 2 == 1) parent.left = node;
                else parent.right = node;
            }
            if (node != null) parents.add(node);
        }
        return parents.get(0);
    }
    //@ -

    public static void main(String[] args) throws IOException {
        //@ io
        BufferedReader in = new BufferedReader(new InputStreamReader(System.in));
        Node root = readTree(in);
        StringBuilder out = new StringBuilder();
        for (List<Integer> line : columns(root)) {
            StringJoiner words = new StringJoiner(" ", "", "\n");
            for (int value : line) words.add(String.valueOf(value));
            out.append(words);
        }
        System.out.print(out);
    //@ -
    }
}
