import java.io.*;
import java.util.*;

public class Main {
    static int[] first = new int[1024], sibling = new int[1024];
    static char[] letter = new char[1024];
    static boolean[] isWord = new boolean[1024];

    static void makeRoom() {
        int size = 2 * first.length;
        first = Arrays.copyOf(first, size);
        sibling = Arrays.copyOf(sibling, size);
        letter = Arrays.copyOf(letter, size);
        isWord = Arrays.copyOf(isWord, size);
    }

    static List<Boolean> run(String[][] ops) {
        //@ start
        // Node 0 is the root. A node knows its first child and its next sibling.
        int nodes = 1;
        List<Boolean> out = new ArrayList<>();
        for (String[] line : ops) {
            String op = line[0], word = line[1];
            int node = 0;
            for (char c : word.toCharArray()) {
                //@ look
                int child = first[node];
                while (child != 0 && letter[child] != c) child = sibling[child];
                //@ missing
                if (child == 0 && !op.equals("insert")) {
                    node = -1;
                    break;
                }
                //@ grow
                if (child == 0) {
                    if (nodes == first.length) makeRoom();
                    child = nodes++;
                    letter[child] = c;
                    sibling[child] = first[node];
                    first[node] = child;
                }
                //@ step
                node = child;
            //@ -
            }
            //@ insert
            if (op.equals("insert")) isWord[node] = true;
            //@ search
            else if (op.equals("search")) out.add(node > 0 && isWord[node]);
            //@ prefix
            else out.add(node > 0);
        //@ -
        }
        //@ done
        return out;
    //@ -
    }

    public static void main(String[] args) throws IOException {
        //@ io
        BufferedReader in = new BufferedReader(new InputStreamReader(System.in));
        int n = Integer.parseInt(in.readLine().trim());
        String[][] ops = new String[n][];
        for (int i = 0; i < n; i++) ops[i] = in.readLine().trim().split(" ");
        StringBuilder out = new StringBuilder();
        for (boolean answer : run(ops)) out.append(answer).append("\n");
        System.out.print(out);
    //@ -
    }
}
