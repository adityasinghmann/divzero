import java.io.*;
import java.util.*;

public class Main {
    static List<List<String>> groupAnagrams(String[] words) {
        //@ start
        Map<String, List<String>> boxes = new HashMap<>();
        for (String word : words) {
            //@ key
            char[] letters = word.toCharArray();
            Arrays.sort(letters);
            String key = new String(letters);
            //@ add
            boxes.computeIfAbsent(key, k -> new ArrayList<>()).add(word);
        //@ -
        }
        //@ order
        List<List<String>> groups = new ArrayList<>(boxes.values());
        for (List<String> group : groups) Collections.sort(group);
        groups.sort(Comparator.comparing(group -> group.get(0)));
        return groups;
    //@ -
    }

    public static void main(String[] args) throws IOException {
        //@ io
        BufferedReader in = new BufferedReader(new InputStreamReader(System.in));
        int n = Integer.parseInt(in.readLine().trim());
        String[] words = new String[n];
        for (int i = 0; i < n; i++) words[i] = in.readLine().trim();
        StringBuilder out = new StringBuilder();
        for (List<String> group : groupAnagrams(words)) {
            out.append(String.join(" ", group)).append("\n");
        }
        System.out.print(out);
    //@ -
    }
}
