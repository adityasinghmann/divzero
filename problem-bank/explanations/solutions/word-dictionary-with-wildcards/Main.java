import java.io.*;
import java.util.*;

public class Main {
    static List<Boolean> run(String[][] ops) {
        //@ start
        List<int[]> children = new ArrayList<>();
        children.add(new int[26]);  // node 0 is the root
        Set<Integer> isWord = new HashSet<>();
        List<Boolean> out = new ArrayList<>();
        for (String[] line : ops) {
            String word = line[1];
            if (line[0].equals("add")) {
                //@ add
                int node = 0;
                for (char c : word.toCharArray()) {
                    if (children.get(node)[c - 'a'] == 0) {
                        children.get(node)[c - 'a'] = children.size();
                        children.add(new int[26]);
                    }
                    node = children.get(node)[c - 'a'];
                }
                //@ end
                isWord.add(node);
            //@ -
            } else {
                //@ begin
                List<Integer> here = List.of(0);
                for (char c : word.toCharArray()) {
                    List<Integer> below = new ArrayList<>();
                    for (int node : here) {
                        //@ dot
                        if (c == '.') {
                            for (int child : children.get(node)) {
                                if (child != 0) below.add(child);
                            }
                        //@ letter
                        } else {
                            int child = children.get(node)[c - 'a'];
                            if (child != 0) below.add(child);
                        }
                    //@ begin
                    }
                    here = below;
                }
                //@ answer
                out.add(here.stream().anyMatch(isWord::contains));
            //@ -
            }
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
