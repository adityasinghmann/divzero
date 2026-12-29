import java.io.*;
import java.util.*;

public class Main {
    static List<Integer> occurrences(String text, String pattern) {
        //@ start
        int m = pattern.length(), k = 0;
        int[] border = new int[m];
        List<Integer> out = new ArrayList<>();
        for (int i = 1; i < m; i++) {
            //@ shorter
            while (k > 0 && pattern.charAt(i) != pattern.charAt(k)) k = border[k - 1];
            //@ longer
            if (pattern.charAt(i) == pattern.charAt(k)) k++;
            border[i] = k;
        //@ -
        }
        //@ scan
        k = 0;
        for (int i = 0; i < text.length(); i++) {
            //@ slide
            while (k > 0 && text.charAt(i) != pattern.charAt(k)) k = border[k - 1];
            //@ match
            if (text.charAt(i) == pattern.charAt(k)) k++;
            //@ found
            if (k == m) {
                out.add(i - m + 1);
                k = border[k - 1];
            }
        //@ -
        }
        //@ done
        return out;
    //@ -
    }

    public static void main(String[] args) throws IOException {
        //@ io
        BufferedReader in = new BufferedReader(new InputStreamReader(System.in));
        List<Integer> found = occurrences(in.readLine().trim(), in.readLine().trim());
        StringBuilder out = new StringBuilder(found.isEmpty() ? "EMPTY" : "");
        for (int i : found) out.append(i).append(" ");
        System.out.println(out);
    //@ -
    }
}
