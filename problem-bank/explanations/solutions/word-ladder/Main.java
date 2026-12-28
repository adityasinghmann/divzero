import java.io.*;
import java.util.*;

public class Main {
    static int ladderLength(String begin, String end, Set<String> unused) {
        //@ start
        Queue<String> waiting = new ArrayDeque<>();
        Map<String, Integer> count = new HashMap<>();
        waiting.add(begin);
        count.put(begin, 1);
        unused.remove(begin);
        //@ take
        while (!waiting.isEmpty()) {
            String word = waiting.remove();
            //@ goal
            if (word.equals(end)) return count.get(word);
            //@ change
            for (int i = 0; i < word.length(); i++) {
                char[] letters = word.toCharArray();
                for (char letter = 'a'; letter <= 'z'; letter++) {
                    letters[i] = letter;
                    String other = new String(letters);
                    if (unused.remove(other)) {
                        waiting.add(other);
                        count.put(other, count.get(word) + 1);
                    }
                }
            }
        //@ -
        }
        //@ none
        return 0;
    //@ -
    }

    public static void main(String[] args) throws IOException {
        //@ io
        BufferedReader in = new BufferedReader(new InputStreamReader(System.in));
        String begin = in.readLine().trim(), end = in.readLine().trim();
        int n = Integer.parseInt(in.readLine().trim());
        Set<String> dictionary = new HashSet<>();
        for (int i = 0; i < n; i++) dictionary.add(in.readLine().trim());
        System.out.println(ladderLength(begin, end, dictionary));
    //@ -
    }
}
