import java.io.*;
import java.util.*;

public class Main {
    static int before(String a, String b) {
        //@ compare
        return (b + a).compareTo(a + b);
    //@ -
    }

    static String largest(String[] words) {
        //@ sort
        Arrays.sort(words, Main::before);
        //@ zero
        if (words[0].equals("0")) return "0";
        //@ join
        return String.join("", words);
    //@ -
    }

    public static void main(String[] args) throws IOException {
        //@ io
        BufferedReader in = new BufferedReader(new InputStreamReader(System.in));
        in.readLine();
        System.out.println(largest(in.readLine().trim().split(" ")));
    //@ -
    }
}
